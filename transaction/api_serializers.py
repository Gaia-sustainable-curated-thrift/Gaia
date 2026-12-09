from rest_framework import serializers

from accounts.models import AccountOrder
from reviews.purchases import eligible_orders
from .models import TransactionOrderState


class TransactionSerializer(serializers.ModelSerializer):
    total = serializers.IntegerField(read_only=True)
    status = serializers.SerializerMethodField()
    expires_at = serializers.SerializerMethodField()

    class Meta:
        model = AccountOrder
        fields = (
            'id',
            'number',
            'date',
            'status',
            'title',
            'condition',
            'image',
            'subtotal',
            'shipping',
            'total',
            'payment_method',
            'expires_at',
            'courier',
            'tracking_number',
            'status_note',
        )
        read_only_fields = fields

    def get_status(self, order):
        state = getattr(order, 'transaction_state', None)

        if state is None or state.status == TransactionOrderState.Status.ACTIVE:
            return order.status

        return state.status

    def get_expires_at(self, order):
        status = self.get_status(order)

        if status != AccountOrder.Status.AWAITING_PAYMENT:
            return None

        reservation = getattr(order, 'product_reservation', None)

        if reservation is None or reservation.is_expired:
            return None

        return reservation.expires_at


class TransactionDetailSerializer(TransactionSerializer):
    product_id = serializers.IntegerField(read_only=True, allow_null=True)
    can_chat_seller = serializers.SerializerMethodField()
    can_review = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()
    can_complete = serializers.SerializerMethodField()

    class Meta(TransactionSerializer.Meta):
        fields = TransactionSerializer.Meta.fields + (
            'product_id', 'recipient', 'phone', 'address', 'can_chat_seller', 'can_review',
            'can_cancel', 'can_complete',
        )
        read_only_fields = fields

    def get_can_chat_seller(self, order):
        return bool(order.product and order.seller_id and not order.product.deleted_at)

    def get_can_review(self, order):
        return eligible_orders(order.user).filter(pk=order.pk).exists()

    def get_can_cancel(self, order):
        reservation = getattr(order, 'product_reservation', None)
        return (
            self.get_status(order) == AccountOrder.Status.AWAITING_PAYMENT
            and (reservation is None or not reservation.is_expired)
        )

    def get_can_complete(self, order):
        return (order.status == AccountOrder.Status.IN_TRANSIT
                and self.get_status(order) == TransactionOrderState.Status.IN_TRANSIT)
