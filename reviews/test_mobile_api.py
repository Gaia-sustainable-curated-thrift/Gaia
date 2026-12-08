"""Mobile tokens and review discovery, using an isolated Django test database."""
from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase, APIClient

from accounts.models import AccountOrder
from products.models import Product
from .models import Review


class ReviewMobileAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.buyer = User.objects.create_user(username='mobile-buyer')
        cls.other = User.objects.create_user(username='mobile-other')
        cls.seller = User.objects.create_user(username='mobile-seller', first_name='Thrift')
        cls.inactive = User.objects.create_user(username='inactive-seller', is_active=False)
        cls.token = Token.objects.create(user=cls.buyer)
        for index in range(2):
            Product.objects.create(seller=cls.seller, title='Coat', slug=f'mobile-coat-{index}', price=100)
        Product.objects.create(seller=cls.inactive, title='Hat', slug='inactive-hat', price=100)

    def url(self, name, *args):
        return reverse(f'reviews_api:{name}', args=args)

    def order(self, **overrides):
        data = dict(user=self.buyer, seller=self.seller, number=f'MOBILE-{AccountOrder.objects.count()}',
                    date=date.today(), status=AccountOrder.Status.COMPLETED, title='Coat',
                    subtotal=100, recipient='Test buyer', address='Test address')
        data.update(overrides)
        return AccountOrder.objects.create(**data)

    def login_token(self, user=None):
        token, _ = Token.objects.get_or_create(user=user or self.buyer)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

    def test_directory_search_and_aggregates_do_not_duplicate_reviews(self):
        for rating in (3, 5):
            Review.objects.create(reviewer=self.buyer, seller=self.seller,
                                  rating=rating, title='Review', comment='Comment')
        response = self.client.get(self.url('seller-list'), {'search': 'Thrift', 'page_size': 1})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        seller = response.data['results'][0]
        self.assertEqual(seller['id'], self.seller.pk)
        self.assertEqual(seller['total_reviews'], 2)
        self.assertEqual(seller['average_rating'], 4)
        self.assertEqual(set(seller), {'id', 'username', 'display_name', 'average_rating', 'total_reviews'})
        self.assertEqual(self.client.get(self.url('seller-list'), {'search': 'unknown'}).data['count'], 0)

    def test_directory_includes_order_only_seller_and_excludes_inactive_and_buyers(self):
        historical = get_user_model().objects.create_user(username='historical-seller')
        self.order(seller=historical)
        ids = {row['id'] for row in self.client.get(self.url('seller-list')).data['results']}
        self.assertEqual(ids, {self.seller.pk, historical.pk})

    def test_eligible_orders_are_private_and_only_include_own_completed_unreviewed(self):
        eligible = self.order()
        self.order(user=self.other)
        self.order(status=AccountOrder.Status.AWAITING_PAYMENT)
        self.order(seller=self.inactive)
        self.order(seller=self.buyer)
        reviewed = self.order()
        Review.objects.create(order=reviewed, reviewer=self.buyer, seller=self.seller,
                              rating=4, title='Done', comment='Already reviewed')
        self.assertEqual(self.client.get(self.url('all-eligible-orders')).status_code, 403)
        self.login_token()
        response = self.client.get(self.url('all-eligible-orders'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        row = response.data['results'][0]
        self.assertEqual(row['id'], eligible.pk)
        self.assertEqual(row['seller_name'], self.seller.username)
        self.assertNotIn('address', row)
        scoped = self.client.get(self.url('eligible-orders', self.seller.pk))
        self.assertEqual(scoped.data, response.data)

    def test_real_token_create_edit_delete_round_trip_without_csrf(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.login_token()
        order = self.order()
        response = self.client.post(self.url('review-list'), {
            'order': order.pk, 'rating': 5, 'title': 'Great seller', 'comment': 'Fast response',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['is_owner'])
        self.assertTrue(response.data['is_verified_purchase'])
        self.assertEqual(response.data['seller_name'], self.seller.username)
        detail = self.url('review-detail', response.data['id'])
        self.assertEqual(self.client.get(self.url('review-mine')).data['count'], 1)
        self.assertEqual(self.client.patch(detail, {'rating': 3}, format='json').status_code, 200)
        self.assertEqual(Review.objects.get().rating, 3)
        self.login_token(self.other)
        self.assertEqual(self.client.patch(detail, {'rating': 1}, format='json').status_code, 403)
        self.assertEqual(self.client.delete(detail).status_code, 403)
        self.login_token()
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(self.url('all-eligible-orders')).data['count'], 1)

    def test_invalid_token_does_not_fall_back_to_guest(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token invalid-test-token')
        for name in ('review-list', 'seller-list', 'all-eligible-orders'):
            response = self.client.get(self.url(name))
            self.assertEqual(response.status_code, 403)
            self.assertIn('Invalid token', str(response.data))

    def test_token_seller_reply_and_buyer_cannot_self_vote(self):
        review = Review.objects.create(order=self.order(), reviewer=self.buyer, seller=self.seller,
                                       rating=5, title='Good', comment='Good service')
        self.login_token()
        self.assertEqual(self.client.post(self.url('review-helpful', review.pk)).status_code, 403)
        self.login_token(self.seller)
        response = self.client.post(self.url('review-reply', review.pk), {'reply': 'Thank you'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['seller_reply'], 'Thank you')
        self.assertEqual(self.client.delete(self.url('review-reply', review.pk)).status_code, 200)
