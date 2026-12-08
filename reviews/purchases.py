"""Read existing order data; never infer a purchase from a product title."""
from accounts.models import AccountOrder


def eligible_orders(buyer, seller=None):
    orders = AccountOrder.objects.filter(
        user=buyer, seller__is_active=True,
        status=AccountOrder.Status.COMPLETED,
        seller_review__isnull=True,
    ).exclude(seller=buyer).order_by('-date', '-pk')
    return orders.filter(seller=seller) if seller is not None else orders
