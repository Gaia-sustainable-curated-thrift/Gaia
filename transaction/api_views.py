from rest_framework import permissions, viewsets

from accounts.models import AccountOrder
from .api_serializers import TransactionSerializer
from .views import expire_reservations


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        # Update order yang sudah melewati deadline sebelum mengirim data.
        expire_reservations()

        return (
            AccountOrder.objects
            .filter(user=self.request.user)
            .select_related(
                'product',
                'seller',
                'transaction_state',
                'product_reservation',
            )
        )
