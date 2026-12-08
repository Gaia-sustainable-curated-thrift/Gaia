from unittest.mock import patch

from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from allauth.socialaccount.providers.oauth2.client import OAuth2Error
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from products.models import Product
from .mobile_auth import token_digest
from .models import (
    AccountOrder, AccountRateLimit, MobileDeletionCode, MobileEmailCode, MobileSession, Profile, WishlistItem,
)


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class MobileAccountAPITests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user('buyer', 'buyer@example.com', 'StrongPass!8462')
        Profile.objects.create(user=self.user, phone='+628123456789', city='Depok', country='Indonesia')
        self.other = get_user_model().objects.create_user('seller', 'seller@example.com', 'StrongPass!1239')
        self.product = Product.objects.create(seller=self.other, title='Jacket', price=125000)
        self.client = APIClient()

    def auth(self):
        token, _ = Token.objects.get_or_create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        return token

    def test_register_reuses_web_validation_and_returns_real_account(self):
        response = self.client.post('/api/accounts/register/', {
            'full_name': 'Mobile Buyer', 'email': 'mobile@example.com',
            'password1': 'UniqueStrong!9864', 'password2': 'UniqueStrong!9864',
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(get_user_model().objects.filter(email='mobile@example.com').exists())
        self.assertTrue(MobileSession.objects.filter(pk=token_digest(response.data['token'])).exists())
        self.assertNotIn('password', response.data['user'])
        self.assertNotIn('sessionid', response.cookies)
        duplicate = self.client.post('/api/accounts/register/', {
            'full_name': 'Other', 'email': 'MOBILE@example.com',
            'password1': 'UniqueStrong!9864', 'password2': 'UniqueStrong!9864',
        }, format='json')
        self.assertEqual(duplicate.status_code, 400)

    def test_login_supports_web_email_and_username_and_logout_revokes(self):
        for identity in ('BUYER@example.com', 'buyer'):
            response = self.client.post('/api/accounts/login/', {
                'username': identity, 'password': 'StrongPass!8462',
            }, format='json')
            self.assertEqual(response.status_code, 200, response.data)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {response.data["token"]}')
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 200)
        self.assertEqual(self.client.post('/api/accounts/logout/').status_code, 204)
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 401)

    def test_mobile_sessions_are_independent_and_expire(self):
        credentials = {'username': 'buyer', 'password': 'StrongPass!8462'}
        one = self.client.post('/api/accounts/login/', credentials, format='json').data['token']
        two = self.client.post('/api/accounts/login/', credentials, format='json').data['token']
        self.assertNotEqual(one, two)
        self.assertFalse(MobileSession.objects.filter(pk=one).exists())
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {one}')
        self.assertEqual(self.client.post('/api/accounts/logout/').status_code, 204)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {two}')
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 200)
        MobileSession.objects.filter(pk=token_digest(two)).update(expires_at=timezone.now())
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 401)

    def test_private_endpoints_reject_guests_even_with_browser_session(self):
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 401)
        self.assertEqual(self.client.get('/api/accounts/wishlist/').status_code, 401)
        self.client.force_login(self.user)
        self.assertEqual(self.client.patch('/api/accounts/me/', {'city': 'Other'}, format='json').status_code, 401)

    def test_profile_patch_is_own_user_and_email_is_immutable(self):
        self.auth()
        response = self.client.patch('/api/accounts/me/', {
            'full_name': 'Updated Buyer', 'username': 'updatedbuyer',
            'phone': '+62 8123456789', 'city': 'Jakarta', 'country': 'Indonesia',
            'email': 'changed@example.com', 'id': self.other.pk,
        }, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated Buyer')
        self.assertEqual(self.user.email, 'buyer@example.com')
        self.assertEqual(self.user.profile.city, 'Jakarta')
        self.assertEqual(self.client.patch('/api/accounts/me/', {'phone': 'invalid'}, format='json').status_code, 400)

    def test_wishlist_shares_web_rows_paginates_and_enforces_ownership(self):
        self.auth()
        response = self.client.post(f'/api/accounts/wishlist/products/{self.product.pk}/')
        self.assertEqual(response.status_code, 200)
        pk = response.data['id']
        self.assertEqual(response.data['product_id'], self.product.pk)
        lookup = f'/api/accounts/wishlist/products/{self.product.pk}/'
        self.assertEqual(self.client.get(lookup).data['item']['id'], pk)
        self.assertTrue(WishlistItem.objects.filter(user=self.user, product_key=self.product.slug, removed=False).exists())
        self.assertEqual(self.client.get('/api/accounts/wishlist/').data['count'], 1)
        self.assertEqual(self.client.delete(f'/api/accounts/wishlist/{pk}/').status_code, 204)
        self.assertIsNone(self.client.get(lookup).data['item'])
        self.assertEqual(self.client.get('/api/accounts/wishlist/').data['count'], 0)
        self.assertEqual(self.client.post(f'/api/accounts/wishlist/{pk}/restore/').status_code, 200)
        foreign = WishlistItem.objects.create(user=self.other, product_key='foreign', title='Private', price=1)
        self.assertEqual(self.client.delete(f'/api/accounts/wishlist/{foreign.pk}/').status_code, 404)
        self.product.status = Product.Status.SOLD
        self.product.save()
        self.assertEqual(self.client.get('/api/accounts/wishlist/').data['count'], 0)

    def test_password_change_and_web_password_reset_revoke_tokens(self):
        self.auth()
        bad = self.client.post('/api/accounts/password/change/', {
            'old_password': 'wrong', 'new_password1': 'NewStrong!8462', 'new_password2': 'NewStrong!8462',
        }, format='json')
        self.assertEqual(bad.status_code, 400)
        response = self.client.post('/api/accounts/password/change/', {
            'old_password': 'StrongPass!8462', 'new_password1': 'NewStrong!8462', 'new_password2': 'NewStrong!8462',
        }, format='json')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 401)
        self.auth()
        self.user.set_password('ResetFromWeb!5378')
        self.user.save()
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 401)

    def test_login_rate_limit_cannot_be_bypassed_with_username_email(self):
        for n in range(10):
            identity = 'buyer' if n % 2 else 'BUYER@example.com'
            self.assertEqual(self.client.post('/api/accounts/login/', {'username': identity, 'password': 'wrong'}, format='json').status_code, 400)
        response = self.client.post('/api/accounts/login/', {'username': 'buyer', 'password': 'StrongPass!8462'}, format='json')
        self.assertEqual(response.status_code, 429)
        self.assertIn('Retry-After', response)

    def test_reset_response_does_not_enumerate_accounts(self):
        known = self.client.post('/api/accounts/password/reset/', {'email': 'buyer@example.com'}, format='json')
        unknown = self.client.post('/api/accounts/password/reset/', {'email': 'unknown@example.com'}, format='json')
        self.assertEqual(known.status_code, 200)
        self.assertEqual(known.data, unknown.data)

    @patch('accounts.mobile_email.randbelow', return_value=123)
    def test_mobile_registration_verifies_email_with_code_and_no_web_session(self, _random):
        response = self.client.post('/api/accounts/register/', {
            'full_name': 'Mobile Buyer', 'email': 'mobile@example.com',
            'password1': 'UniqueStrong!9864', 'password2': 'UniqueStrong!9864',
            'verification_delivery': 'code',
        }, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertIn('000123', mail.outbox[0].body)
        self.assertNotIn('http', mail.outbox[0].body)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {response.data["token"]}')
        self.assertEqual(self.client.post('/api/accounts/verify/confirm/', {'code': '000124'}).status_code, 400)
        response = self.client.post('/api/accounts/verify/confirm/', {'code': '000123'})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertTrue(response.data['email_verified'])
        self.assertFalse(MobileEmailCode.objects.filter(purpose='verify').exists())
        self.assertNotIn('sessionid', response.cookies)

    @patch('accounts.mobile_email.randbelow', return_value=123)
    def test_mobile_reset_is_one_time_and_revokes_all_sessions(self, _random):
        credentials = {'username': 'buyer', 'password': 'StrongPass!8462'}
        token = self.client.post('/api/accounts/login/', credentials, format='json').data['token']
        old_token = Token.objects.create(user=self.user)
        send = '/api/accounts/password/reset/code/'
        known = self.client.post(send, {'email': self.user.email})
        unknown = self.client.post(send, {'email': 'unknown@example.com'})
        self.assertEqual(known.data, unknown.data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('000123', mail.outbox[0].body)
        confirm = '/api/accounts/password/reset/confirm/'
        data = {
            'email': self.user.email, 'code': '000123',
            'new_password1': 'NewStrong!8462', 'new_password2': 'NewStrong!8462',
        }
        self.assertEqual(self.client.post(confirm, {**data, 'code': '000124'}).status_code, 400)
        self.assertEqual(self.client.post(confirm, {**data, 'new_password2': 'mismatch'}).status_code, 400)
        response = self.client.post(confirm, data)
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(self.client.post(confirm, data).status_code, 400)
        for key in (token, old_token.key):
            self.client.credentials(HTTP_AUTHORIZATION=f'Token {key}')
            self.assertEqual(self.client.get('/api/accounts/me/').status_code, 401)
        response = self.client.post('/api/accounts/login/', {**credentials, 'password': 'NewStrong!8462'})
        self.assertEqual(response.status_code, 200, response.data)

    @patch('accounts.api_views._send_verification_email', side_effect=OSError)
    def test_verification_delivery_failure_and_cooldown(self, send):
        self.auth()
        self.assertEqual(self.client.post('/api/accounts/verify/resend/').status_code, 503)
        send.side_effect = None
        send.return_value = False
        self.assertEqual(self.client.post('/api/accounts/verify/resend/').status_code, 429)

    def test_delete_requires_password_confirmation_and_no_pending_orders(self):
        self.auth()
        data = {'password': 'StrongPass!8462', 'confirmation': 'DELETE', 'acknowledge': True}
        self.assertEqual(self.client.delete('/api/accounts/me/', {**data, 'password': 'wrong'}, format='json').status_code, 400)
        order = AccountOrder.objects.create(
            user=self.user, number='PENDING', date='2026-11-20', status='awaiting_payment',
            title='Jacket', subtotal=100, recipient='Buyer', address='Depok',
        )
        self.assertEqual(self.client.delete('/api/accounts/me/', data, format='json').status_code, 400)
        order.status = 'completed'
        order.save()
        self.assertEqual(self.client.delete('/api/accounts/me/', data, format='json').status_code, 204)
        self.assertFalse(get_user_model().objects.filter(pk=self.user.pk).exists())

    def test_sold_listing_history_is_private_and_excludes_deleted_items(self):
        own_sold = Product.objects.create(seller=self.user, title='Own sold', price=1000, status='sold')
        own_active = Product.objects.create(seller=self.user, title='Own active', price=1000)
        Product.objects.create(seller=self.user, title='Own deleted', price=1000, deleted_at=timezone.now())
        self.product.status = Product.Status.SOLD
        self.product.save()
        self.assertEqual(self.client.get('/api/accounts/products/').status_code, 401)
        self.auth()
        all_products = self.client.get('/api/accounts/products/')
        self.assertEqual(all_products.data['totals'], {'all': 2, 'available': 1, 'sold': 1})
        self.assertEqual({row['id'] for row in all_products.data['results']}, {own_active.id, own_sold.id})
        response = self.client.get('/api/accounts/products/', {'status': 'sold'})
        self.assertEqual([x['id'] for x in response.data['results']], [own_sold.id])
        self.assertEqual(response.data['results'][0]['status'], 'sold')
        self.assertEqual(self.client.get('/api/accounts/products/', {'status': 'invalid'}).status_code, 400)

    @patch('accounts.api_views.randbelow', return_value=42)
    def test_external_account_can_delete_with_email_code_and_revokes_access(self, _random):
        self.user.set_unusable_password()
        self.user.save()
        self.auth()
        self.assertEqual(self.client.post('/api/accounts/me/deletion-code/').status_code, 400)
        EmailAddress.objects.create(user=self.user, email=self.user.email, verified=True, primary=True)
        data = {'confirmation': 'DELETE', 'acknowledge': True}
        self.assertEqual(self.client.delete('/api/accounts/me/', data, format='json').status_code, 400)
        response = self.client.post('/api/accounts/me/deletion-code/')
        self.assertEqual(response.status_code, 200, response.data)
        self.assertNotIn('000042', str(response.data))
        self.assertIn('000042', mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].to, [self.user.email])
        self.assertNotEqual(MobileDeletionCode.objects.get(user=self.user).digest, '000042')
        self.assertEqual(self.client.post('/api/accounts/me/deletion-code/').status_code, 429)
        self.assertEqual(self.client.delete('/api/accounts/me/', {**data, 'code': '000043'}, format='json').status_code, 400)
        response = self.client.delete('/api/accounts/me/', {**data, 'code': '000042'}, format='json')
        self.assertEqual(response.status_code, 204, response.data)
        self.assertEqual(self.client.get('/api/accounts/me/').status_code, 401)

    @patch('accounts.api_views.randbelow', return_value=42)
    def test_expired_deletion_code_cannot_delete_account(self, _random):
        self.user.set_unusable_password()
        self.user.save()
        self.auth()
        EmailAddress.objects.create(user=self.user, email=self.user.email, verified=True, primary=True)
        self.assertEqual(self.client.post('/api/accounts/me/deletion-code/').status_code, 200)
        MobileDeletionCode.objects.filter(user=self.user).update(expires_at=timezone.now())
        response = self.client.delete('/api/accounts/me/', {
            'confirmation': 'DELETE', 'acknowledge': True, 'code': '000042',
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertTrue(get_user_model().objects.filter(pk=self.user.pk).exists())

    @override_settings(SOCIALACCOUNT_PROVIDERS={'google': {'APP': {'client_id': 'gaia-google-client', 'secret': ''}}})
    @patch('allauth.socialaccount.providers.google.views._verify_and_decode')
    def test_google_signup_and_existing_link_return_drf_token_without_browser_cookie(self, verify):
        verify.return_value = {
            'sub': 'google-mobile-user', 'email': 'gaia-mobile@gmail.com',
            'email_verified': True, 'given_name': 'Google', 'family_name': 'Buyer',
        }
        self.assertEqual(self.client.get('/api/accounts/google/').data, {'client_id': 'gaia-google-client'})
        for _ in range(2):
            response = self.client.post('/api/accounts/google/', {'id_token': 'signed-id-token'}, format='json')
            self.assertEqual(response.status_code, 200, response.data)
            self.assertNotIn('sessionid', response.cookies)
            self.assertFalse(response.data['user']['has_password'])
        self.assertEqual(SocialAccount.objects.filter(provider='google', uid='google-mobile-user').count(), 1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {response.data["token"]}')
        self.assertEqual(self.client.get('/api/accounts/me/').data['email'], 'gaia-mobile@gmail.com')
        self.assertEqual(verify.call_args.kwargs['app'].client_id, 'gaia-google-client')

    @override_settings(SOCIALACCOUNT_PROVIDERS={'google': {'APP': {'client_id': 'gaia-google-client', 'secret': ''}}})
    @patch('allauth.socialaccount.providers.google.views._verify_and_decode')
    def test_invalid_google_token_and_unlinked_external_email_cannot_own_existing_account(self, verify):
        verify.side_effect = OAuth2Error('bad audience')
        response = self.client.post('/api/accounts/google/', {'id_token': 'invalid'}, format='json')
        self.assertEqual(response.status_code, 400)
        verify.side_effect = None
        verify.return_value = {
            'sub': 'google-unlinked', 'email': self.user.email, 'email_verified': True,
        }
        response = self.client.post('/api/accounts/google/', {'id_token': 'signed'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Token.objects.filter(user=self.user).exists())
        self.assertFalse(MobileSession.objects.filter(user=self.user).exists())
