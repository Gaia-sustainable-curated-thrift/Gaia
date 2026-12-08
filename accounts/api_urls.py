from django.urls import path
from . import api_views as api

urlpatterns = [
    path('register/', api.RegisterView.as_view(), name='api-register'),
    path('login/', api.LoginView.as_view(), name='api-login'),
    path('google/', api.GoogleLoginView.as_view(), name='api-google-login'),
    path('logout/', api.LogoutView.as_view(), name='api-logout'),
    path('me/', api.MeView.as_view(), name='api-me'),
    path('me/deletion-code/', api.DeletionCodeView.as_view(), name='api-deletion-code'),
    path('products/', api.MyProductsView.as_view(), name='api-my-products'),
    path('wishlist/', api.WishlistView.as_view(), name='api-wishlist'),
    path('wishlist/products/<int:pk>/', api.WishlistAddView.as_view(), name='api-wishlist-add'),
    path('wishlist/<int:pk>/', api.WishlistItemView.as_view(), name='api-wishlist-item'),
    path('wishlist/<int:pk>/restore/', api.WishlistRestoreView.as_view(), name='api-wishlist-restore'),
    path('verify/resend/', api.ResendVerificationView.as_view(), name='api-verify-resend'),
    path('verify/code/', api.VerificationCodeView.as_view(), name='api-verification-code'),
    path('verify/confirm/', api.VerifyEmailView.as_view(), name='api-verify-email'),
    path('password/change/', api.ChangePasswordView.as_view(), name='api-password-change'),
    path('password/reset/', api.ResetPasswordView.as_view(), name='api-password-reset'),
    path('password/reset/code/', api.ResetPasswordCodeView.as_view(), name='api-password-reset-code'),
    path('password/reset/confirm/', api.ResetPasswordConfirmView.as_view(), name='api-password-reset-confirm'),
]
