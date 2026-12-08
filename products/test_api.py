from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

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
        self.client.force_authenticate(self.seller)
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
        token = Token.objects.create(user=self.seller)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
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
