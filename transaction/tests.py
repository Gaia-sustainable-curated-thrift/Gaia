from unittest.mock import patch
from datetime import timedelta
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from django.utils import timezone

from transaction.models import ProductReservation, TransactionOrderState
from transaction.views import expire_reservations

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import AccountOrder
from accounts.mobile_auth import issue_mobile_session
from chat.models import Message
from chat.services import respond_to_offer, send_message, start_conversation
from products import cart
from products.models import BasketItem, Product


class SingleItemCheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.seller = get_user_model().objects.create_user('checkout-seller')
        cls.buyer = get_user_model().objects.create_user('checkout-buyer')
        cls.other_buyer = get_user_model().objects.create_user('checkout-other')
        cls.product = Product.objects.create(seller=cls.seller, title='Single Shirt', price=130000)

    def prepare_checkout(self, client, quantity=1):
        session = client.session
        session['bag'] = {str(self.product.pk): quantity}
        session['transaction_address'] = {
            'recipient': 'Buyer', 'phone': '08123456789', 'address': 'Sample Street',
            'city': 'Depok', 'postal_code': '16424', 'country': 'Indonesia',
        }
        session['transaction_payment'] = 'bank_transfer'
        session.save()

    def test_mobile_bag_confirmation_and_order_use_the_buyers_accepted_offer(self):
        BasketItem.objects.create(user=self.buyer, product=self.product)
        BasketItem.objects.create(user=self.other_buyer, product=self.product)
        conversation = start_conversation(self.buyer, self.product)
        offer = send_message(
            conversation, self.buyer, kind=Message.Kind.OFFER, offer_price=95000,
        )
        respond_to_offer(offer, self.seller, accept=True)

        api = APIClient()
        other = APIClient()
        api.credentials(HTTP_AUTHORIZATION=f'Token {issue_mobile_session(self.buyer)}')
        other.credentials(HTTP_AUTHORIZATION=f'Token {issue_mobile_session(self.other_buyer)}')
        row = api.get('/api/bag/').data['items'][0]
        self.assertEqual(row['price'], 130000)
        self.assertEqual(row['checkout_price'], 95000)
        self.assertEqual(other.get('/api/bag/').data['items'][0]['checkout_price'], 130000)

        payload = {
            'recipient': 'Buyer', 'phone': '081234', 'address': 'Sample Street',
            'city': 'Depok', 'postal_code': '16424', 'country': 'Indonesia',
            'payment_method': 'bank_transfer', 'product_ids': [self.product.pk],
            'expected_prices': {str(self.product.pk): 130000},
        }
        stale = api.post('/api/transactions/checkout/', payload, format='json')
        self.assertEqual(stale.status_code, 409)
        self.assertFalse(AccountOrder.objects.exists())
        self.assertTrue(BasketItem.objects.filter(user=self.buyer, product=self.product).exists())

        payload['expected_prices'][str(self.product.pk)] = 95000
        created = api.post('/api/transactions/checkout/', payload, format='json')
        self.assertEqual(created.status_code, 201, created.data)
        order = AccountOrder.objects.get(user=self.buyer)
        self.assertEqual(created.data['orders'][0]['total'], 95000)
        self.assertEqual(order.subtotal, 95000)
        detail_route = f'/api/transactions/{order.pk}/'
        detail = api.get(detail_route)
        self.assertEqual(detail.data['product_id'], self.product.pk)
        self.assertEqual(detail.data['recipient'], 'Buyer')
        self.assertTrue(detail.data['can_chat_seller'])
        self.assertFalse(detail.data['can_review'])
        self.assertEqual(other.get(detail_route).status_code, 404)
        self.assertTrue(detail.data['can_cancel'])
        self.assertFalse(detail.data['can_complete'])
        self.assertEqual(other.post(detail_route + 'cancel/').status_code, 404)
        self.assertEqual(api.post(detail_route + 'complete/').status_code, 409)
        order.status = AccountOrder.Status.IN_TRANSIT
        order.save(update_fields=['status'])
        TransactionOrderState.objects.filter(order=order).update(
            status=TransactionOrderState.Status.IN_TRANSIT,
        )
        self.assertTrue(api.get(detail_route).data['can_complete'])
        self.assertEqual(api.post(detail_route + 'cancel/').status_code, 409)
        completed = api.post(detail_route + 'complete/')
        self.assertEqual(completed.status_code, 200)
        self.assertTrue(completed.data['can_review'])
        self.assertFalse(completed.data['can_complete'])
        self.assertEqual(api.post(detail_route + 'complete/').status_code, 200)

    def test_mobile_can_cancel_and_release_reserved_product(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        self.client.post(reverse('transaction:confirmation'))
        order = AccountOrder.objects.get(user=self.buyer)
        api = APIClient()
        api.credentials(HTTP_AUTHORIZATION=f'Token {issue_mobile_session(self.buyer)}')
        path = f'/api/transactions/{order.pk}/cancel/'
        result = api.post(path)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data['status'], 'cancelled')
        self.assertFalse(result.data['can_cancel'])
        self.assertFalse(ProductReservation.objects.filter(order=order).exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.status, Product.Status.AVAILABLE)
        self.assertEqual(api.post(path).status_code, 200)

    def test_checkout_reserves_one_item_even_if_an_old_session_has_a_larger_quantity(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client, quantity=99)
        response = self.client.post(reverse('transaction:confirmation'))
        self.assertEqual(response.status_code, 302)
        order = AccountOrder.objects.get(user=self.buyer)
        self.product.refresh_from_db()
        self.assertEqual(order.subtotal, 130000)
        self.assertEqual(order.product_id, self.product.pk)
        self.assertEqual(order.seller_id, self.seller.pk)
        self.assertEqual(order.status, AccountOrder.Status.AWAITING_PAYMENT)
        self.assertEqual(self.product.status, Product.Status.SOLD)
        self.assertNotIn('bag', self.client.session)
        self.assertTrue(self.seller.products.filter(pk=self.product.pk).exists())

    def test_refresh_and_repeated_confirmation_do_not_create_duplicate_orders(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        self.client.post(reverse('transaction:confirmation'))
        self.assertEqual(self.client.get(reverse('transaction:confirmation')).status_code, 200)
        self.assertEqual(self.client.post(reverse('transaction:confirmation')).status_code, 200)
        self.assertEqual(AccountOrder.objects.filter(product=self.product).count(), 1)

    def test_second_buyer_cannot_purchase_a_product_already_reserved_by_the_first(self):
        other = Client()
        other.force_login(self.other_buyer)
        self.prepare_checkout(other)
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        self.client.post(reverse('transaction:confirmation'))
        response = other.post(reverse('transaction:confirmation'))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(AccountOrder.objects.filter(user=self.other_buyer).exists())
        self.assertEqual(AccountOrder.objects.filter(product=self.product).count(), 1)
        self.assertEqual(cart.items(other.session), [])

    def test_availability_is_rechecked_after_a_stale_cart_was_read(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        stale_items = cart.items(self.client.session)
        Product.objects.filter(pk=self.product.pk).update(status=Product.Status.SOLD)
        with patch('transaction.views.cart.items', return_value=stale_items):
            response = self.client.post(reverse('transaction:confirmation'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('transaction:checkout'))
        self.assertFalse(AccountOrder.objects.exists())

    def test_confirmation_preview_does_not_create_an_order_or_mark_an_item_sold(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        self.assertEqual(self.client.get(reverse('transaction:confirmation')).status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.status, Product.Status.AVAILABLE)
        self.assertFalse(AccountOrder.objects.exists())

    def test_order_is_rolled_back_if_reserving_the_product_fails(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        with patch('transaction.views.Product.save', side_effect=IntegrityError('Reservation failed')):
            with self.assertRaises(IntegrityError):
                self.client.post(reverse('transaction:confirmation'))
        self.product.refresh_from_db()
        self.assertEqual(self.product.status, Product.Status.AVAILABLE)
        self.assertFalse(AccountOrder.objects.exists())

    def test_product_deleted_after_reading_the_cart_cannot_be_ordered(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        stale_items = cart.items(self.client.session)
        self.product.delete()
        with patch('transaction.views.cart.items', return_value=stale_items):
            response = self.client.post(reverse('transaction:confirmation'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('transaction:checkout'))
        self.assertFalse(AccountOrder.objects.exists())

    def test_order_history_stays_accessible_when_the_public_product_is_sold(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        self.client.post(reverse('transaction:confirmation'))
        order = AccountOrder.objects.get(user=self.buyer)
        self.assertEqual(self.client.get(reverse('products:detail', args=[self.product.slug])).status_code, 404)
        self.assertEqual(self.client.get(reverse('order_detail', args=[order.pk])).status_code, 200)
        self.assertEqual(order.title, 'Single Shirt')

    def test_confirmation_still_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.buyer)
        self.prepare_checkout(client)
        self.assertEqual(client.post(reverse('transaction:confirmation')).status_code, 403)
        self.assertFalse(AccountOrder.objects.exists())


    def test_expired_payment_releases_product_reservation(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        self.client.post(reverse('transaction:confirmation'))

        order = AccountOrder.objects.get(user=self.buyer)
        reservation = ProductReservation.objects.get(order=order)

        ProductReservation.objects.filter(pk=reservation.pk).update(
            expires_at=timezone.now() - timedelta(minutes=1)
        )

        expire_reservations()

        order.refresh_from_db()
        self.product.refresh_from_db()

        self.assertEqual(
            TransactionOrderState.objects.get(order=order).status,
            TransactionOrderState.Status.EXPIRED,
        )
        self.assertFalse(
            ProductReservation.objects.filter(order=order).exists()
        )
        self.assertEqual(
            self.product.status,
            Product.Status.AVAILABLE,
        )


    def test_transaction_api_returns_expired_status(self):
        self.client.force_login(self.buyer)
        self.prepare_checkout(self.client)
        self.client.post(reverse('transaction:confirmation'))

        order = AccountOrder.objects.get(user=self.buyer)
        reservation = ProductReservation.objects.get(order=order)

        ProductReservation.objects.filter(pk=reservation.pk).update(
            expires_at=timezone.now() - timedelta(minutes=1)
        )

        token, _ = Token.objects.get_or_create(user=self.buyer)

        api_client = APIClient()
        api_client.credentials(
            HTTP_AUTHORIZATION=f'Token {token.key}'
        )

        response = api_client.get('/api/transactions/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], 'expired')
        self.assertIsNone(response.data[0]['expires_at'])
