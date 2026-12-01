from rest_framework import permissions, viewsets

from accounts.models import AccountOrder
from .api_serializers import TransactionSerializer


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return (
            AccountOrder.objects
            .filter(user=self.request.user)
            .select_related('product', 'seller')
        )
