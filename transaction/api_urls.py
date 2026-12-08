from rest_framework.routers import DefaultRouter

from .api_views import TransactionViewSet

router = DefaultRouter()
router.register('', TransactionViewSet, basename='api-transaction')

urlpatterns = router.urls
