from django.urls import path
from rest_framework.routers import DefaultRouter

from .api_views import CheckoutAPIView, TransactionViewSet

router = DefaultRouter()
router.register('', TransactionViewSet, basename='api-transaction')

urlpatterns = [
    path('checkout/', CheckoutAPIView.as_view(), name='api-transaction-checkout'),
    *router.urls,
]
