from rest_framework import serializers

from accounts.models import AccountOrder


class TransactionSerializer(serializers.ModelSerializer):
    total = serializers.IntegerField(read_only=True)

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
        )
        read_only_fields = fields
