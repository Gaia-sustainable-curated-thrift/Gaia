from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from accounts.mobile_auth import issue_mobile_session

from .models import Category, Product


class ProductApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.seller = get_user_model().objects.create_user(
            username='seller',
            password='test-password',
        )
        self.other = get_user_model().objects.create_user(
            username='other',
            password='test-password',
        )
        self.category = Category.objects.create(name='Tops')
        self.product = Product.objects.create(
            seller=self.seller,
            title='Vintage jacket',
            price=150000,
            category=self.category,
        )

    def test_list_returns_product_json(self):
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]['title'], 'Vintage jacket')
        self.assertEqual(response.data[0]['category_name'], 'Tops')

    def test_detail_returns_product(self):
        response = self.client.get(f'/api/products/{self.product.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['price'], 150000)
        self.assertEqual(response.data['seller_id'], self.seller.pk)

    def test_detail_returns_real_seller_review_and_active_wishlist_counts(self):
        from accounts.models import WishlistItem
        from reviews.models import Review

        Review.objects.create(
            seller=self.seller, reviewer=self.other, rating=4,
            title='Great', comment='Great seller',
        )
        WishlistItem.objects.create(
            user=self.other, product_key=self.product.slug,
            title=self.product.title, price=self.product.price,
        )
        response = self.client.get(f'/api/products/{self.product.pk}/')
        self.assertEqual(response.data['seller_average_rating'], 4)
        self.assertEqual(response.data['seller_review_count'], 1)
        self.assertEqual(response.data['wishlist_count'], 1)
        WishlistItem.objects.filter(user=self.other).update(removed=True)
        response = self.client.get(f'/api/products/{self.product.pk}/')
        self.assertEqual(response.data['wishlist_count'], 0)

    def test_department_is_category_parent_and_missing_parent_is_null(self):
        women = Category.objects.create(name='Women')
        self.category.parent = women
        self.category.save()
        response = self.client.get('/api/products/')
        self.assertEqual(response.data[0]['department'], 'Women')
        self.category.parent = None
        self.category.save()
        response = self.client.get(f'/api/products/{self.product.pk}/')
        self.assertIsNone(response.data['department'])

    def test_authenticated_user_can_create_listing(self):
        token = Token.objects.create(user=self.seller)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.client.post('/api/products/', {
            'title': 'Second hand shirt',
            'price': 50000,
            'category': self.category.pk,
            'condition': Product.Condition.GOOD,
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Product.objects.get(pk=response.data['id']).seller, self.seller)

    def test_category_api_returns_children_and_department(self):
        women = Category.objects.create(name='Women')
        self.category.parent = women
        self.category.save()
        response = self.client.get('/api/product-categories/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            {'id': self.category.pk, 'name': 'Tops', 'department': 'Women'},
            response.data,
        )

    def test_multipart_listing_accepts_mobile_token_and_validates_category(self):
        women = Category.objects.create(name='Women')
        self.category.parent = women
        self.category.save()
        token = issue_mobile_session(self.seller)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token}')
        response = self.client.post('/api/products/', {
            'title': 'Mobile listing', 'price': '100000',
            'category': str(self.category.pk), 'condition': 'good',
        }, format='multipart')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Product.objects.get(pk=response.data['id']).seller, self.seller)
        response = self.client.post('/api/products/', {
            'title': 'Invalid', 'price': '0', 'category': str(women.pk),
        }, format='multipart')
        self.assertEqual(response.status_code, 400)

    def test_only_owner_can_edit_or_delete_listing(self):
        self.client.force_authenticate(self.other)
        response = self.client.patch(
            f'/api/products/{self.product.pk}/',
            {'title': 'Changed'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.delete(f'/api/products/{self.product.pk}/').status_code, 403)

    def test_owner_can_update_and_soft_delete_listing(self):
        self.client.force_authenticate(self.seller)
        response = self.client.patch(
            f'/api/products/{self.product.pk}/',
            {'title': 'Updated jacket'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.title, 'Updated jacket')
        self.assertEqual(self.client.delete(f'/api/products/{self.product.pk}/').status_code, 204)
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())


class LocalFlutterCorsTests(TestCase):
    def test_localhost_flutter_origin_is_allowed(self):
        response = self.client.options(
            '/api/products/',
            HTTP_ORIGIN='http://localhost:53723',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='GET',
        )
        self.assertEqual(response['Access-Control-Allow-Origin'], 'http://localhost:53723')

    def test_non_local_origin_is_not_allowed(self):
        response = self.client.options(
            '/api/products/',
            HTTP_ORIGIN='https://untrusted.example',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='GET',
        )
        self.assertNotIn('Access-Control-Allow-Origin', response)


class ProductQueryTests(TestCase):
    """Pencarian, filter, urutan, dan pagination opsional pada daftar produk."""

    def setUp(self):
        self.client = APIClient()
        seller = get_user_model().objects.create_user(username='seller', password='test-password')
        women = Category.objects.create(name='Women')
        men = Category.objects.create(name='Men')
        self.tops = Category.objects.create(name='Tops', parent=women)
        self.bags = Category.objects.create(name='Bags', parent=men)
        make = lambda title, price, category, condition: Product.objects.create(
            seller=seller, title=title, price=price, category=category,
            condition=condition, description='',
        )
        self.silk = make('Silk shirt', 100000, self.tops, 'excellent')
        self.coat = make('Wool coat', 300000, self.tops, 'good')
        self.bag = make('Leather bag', 200000, self.bags, 'signs_of_wear')

    def titles(self, query):
        response = self.client.get(f'/api/products/{query}')
        self.assertEqual(response.status_code, 200)
        rows = response.data['results'] if isinstance(response.data, dict) else response.data
        return [row['title'] for row in rows]

    def test_without_parameters_the_full_list_is_returned(self):
        response = self.client.get('/api/products/')
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 3)

    def test_search_matches_title_and_category(self):
        self.assertEqual(self.titles('?search=silk'), ['Silk shirt'])
        self.assertEqual(self.titles('?search=bags'), ['Leather bag'])

    def test_filters_by_category_department_condition_and_price(self):
        self.assertEqual(sorted(self.titles(f'?category={self.tops.pk}')), ['Silk shirt', 'Wool coat'])
        self.assertEqual(self.titles('?department=men'), ['Leather bag'])
        self.assertEqual(sorted(self.titles('?condition=excellent,good')), ['Silk shirt', 'Wool coat'])
        self.assertEqual(self.titles('?min_price=150000&max_price=250000'), ['Leather bag'])

    def test_ordering_by_price(self):
        self.assertEqual(self.titles('?ordering=price'), ['Silk shirt', 'Leather bag', 'Wool coat'])
        self.assertEqual(self.titles('?ordering=-price')[0], 'Wool coat')

    def test_invalid_parameters_return_400_with_field_errors(self):
        for query, field in (
            ('?min_price=abc', 'min_price'),
            ('?category=-1', 'category'),
            ('?condition=ancient', 'condition'),
            ('?min_price=500&max_price=100', 'min_price'),
        ):
            response = self.client.get(f'/api/products/{query}')
            self.assertEqual(response.status_code, 400, query)
            self.assertIn(field, response.data)

    def test_pagination_is_opt_in(self):
        response = self.client.get('/api/products/?page=1&page_size=2')
        self.assertEqual(response.data['count'], 3)
        self.assertEqual(len(response.data['results']), 2)
        self.assertIsNotNone(response.data['next'])
        second = self.client.get(response.data['next'])
        self.assertEqual(len(second.data['results']), 1)

    def test_filters_do_not_affect_detail(self):
        response = self.client.get(f'/api/products/{self.coat.pk}/?condition=excellent')
        self.assertEqual(response.status_code, 200)


class ProductSafetyTests(TestCase):
    """Rate limiting dan error handling khusus API Product."""

    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.client = APIClient()

    def test_rate_limit_returns_429_json_after_the_limit(self):
        from .api_views import ProductAnonThrottle

        with mock.patch.object(ProductAnonThrottle, 'THROTTLE_RATES', {'product_anon': '2/minute'}):
            self.assertEqual(self.client.get('/api/products/').status_code, 200)
            self.assertEqual(self.client.get('/api/products/').status_code, 200)
            response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, 429)
        self.assertIn('detail', response.data)
        self.assertIn('Retry-After', response)

    def test_unexpected_error_is_json_not_html(self):
        from .api_views import ProductViewSet

        with mock.patch.object(ProductViewSet, 'list', side_effect=RuntimeError('boom')), \
                self.assertLogs('products.api_views', level='ERROR'):
            response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response['Content-Type'], 'application/json')
        self.assertEqual(response.json()['status_code'], 500)

    def test_known_errors_keep_their_original_shape(self):
        response = self.client.get('/api/products/999999/')
        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.json())
