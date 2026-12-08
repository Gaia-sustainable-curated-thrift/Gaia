from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .account_bag import account_products, add_to_account_bag, merge_guest_products
from .models import BasketItem, Product


class AccountBagTests(TestCase):
    def setUp(self):
        user = get_user_model()
        self.buyer = user.objects.create_user(username='bag-buyer')
        self.seller = user.objects.create_user(username='bag-seller')
        self.product = Product.objects.create(seller=self.seller, title='Coat', price=100)

    def test_add_is_idempotent_and_account_specific(self):
        self.assertTrue(add_to_account_bag(self.buyer, self.product))
        self.assertFalse(add_to_account_bag(self.buyer, self.product))
        self.assertEqual(BasketItem.objects.filter(user=self.buyer).count(), 1)
        self.assertEqual(list(account_products(self.buyer)), [self.product])

    def test_web_guest_login_and_mobile_share_bag(self):
        self.client.post(f'/products/bag/add/{self.product.slug}/')
        self.client.force_login(self.buyer)
        self.client.get('/products/')
        api = APIClient()
        token = Token.objects.create(user=self.buyer)
        api.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = api.get('/api/bag/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([row['id'] for row in response.data['items']], [self.product.pk])
        response = api.delete('/api/bag/', {'product_id': self.product.pk}, format='json')
        self.assertEqual(response.status_code, 204)
        self.assertEqual(list(account_products(self.buyer)), [])

    def test_mobile_merge_ignores_own_and_sold_products(self):
        own = Product.objects.create(seller=self.buyer, title='Mine', price=10)
        api = APIClient()
        api.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=self.buyer).key}')
        response = api.post('/api/bag/merge/', {
            'product_ids': [self.product.pk, own.pk, 999999],
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['merged_ids'], [self.product.pk])
        self.assertEqual(api.post('/api/bag/', {'product_id': own.pk}, format='json').status_code, 400)
        self.assertEqual(api.post('/api/bag/merge/', {'product_ids': [True]}, format='json').status_code, 400)
        self.assertEqual(list(account_products(self.seller)), [])

    def test_mobile_add_is_visible_in_web_and_web_remove_is_visible_to_mobile(self):
        api = APIClient()
        api.credentials(HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=self.buyer).key}')
        self.assertEqual(api.post('/api/bag/', {'product_id': self.product.pk}, format='json').status_code, 201)
        self.client.force_login(self.buyer)
        response = self.client.get('/products/')
        self.assertEqual(response.context['bag_count'], 1)
        self.client.post(f'/products/bag/remove/{self.product.slug}/')
        self.assertEqual(api.get('/api/bag/').data['items'], [])

    def test_guest_cannot_use_account_api(self):
        api = APIClient()
        self.assertEqual(api.get('/api/bag/').status_code, 401)
        self.assertEqual(api.post('/api/bag/', {'product_id': self.product.pk}, format='json').status_code, 401)

    def test_cannot_add_own_or_unavailable_product(self):
        with self.assertRaises(ValueError):
            add_to_account_bag(self.seller, self.product)
        self.product.status = Product.Status.SOLD
        self.product.save()
        with self.assertRaises(ValueError):
            add_to_account_bag(self.buyer, self.product)

    def test_merge_skips_unavailable_and_own_items_and_duplicates(self):
        own = Product.objects.create(seller=self.buyer, title='Mine', price=10)
        sold = Product.objects.create(seller=self.seller, title='Sold', price=10, status=Product.Status.SOLD)
        add_to_account_bag(self.buyer, self.product)
        merge_guest_products(self.buyer, [self.product.pk, self.product.pk, own.pk, sold.pk, 999999])
        self.assertEqual(list(account_products(self.buyer)), [self.product])
