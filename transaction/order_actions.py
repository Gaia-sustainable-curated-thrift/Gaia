from django.db import transaction as db_transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from accounts.models import AccountOrder
from products.models import Product

from .models import ProductReservation, TransactionOrderState


def get_order_state(order):
    legacy_status = {
        AccountOrder.Status.IN_TRANSIT: TransactionOrderState.Status.IN_TRANSIT,
        AccountOrder.Status.COMPLETED: TransactionOrderState.Status.COMPLETED,
    }.get(order.status, TransactionOrderState.Status.ACTIVE)
    state, _ = TransactionOrderState.objects.get_or_create(
        order=order, defaults={'status': legacy_status},
    )
    return state


def release_order_reservation(order):
    # Only release the reservation belonging to this order, never a newer buyer's.
    reservation = ProductReservation.objects.filter(order=order).first()
    if reservation is None:
        return
    product = Product.objects.select_for_update().filter(pk=reservation.product_id).first()
    if product is not None and product.status == Product.Status.SOLD:
        product.status = Product.Status.AVAILABLE
        product.save(update_fields=['status'])
    reservation.delete()


def expire_reservations():
    expired_ids = list(ProductReservation.objects.filter(
        expires_at__lte=timezone.now()
    ).values_list('order_id', flat=True))
    for order_id in expired_ids:
        with db_transaction.atomic():
            order = AccountOrder.objects.select_for_update().filter(pk=order_id).first()
            if order is None:
                continue
            reservation = ProductReservation.objects.filter(order=order).first()
            if reservation is None or not reservation.is_expired:
                continue
            state = get_order_state(order)
            if state.status == TransactionOrderState.Status.ACTIVE and order.status == AccountOrder.Status.AWAITING_PAYMENT:
                state.status = TransactionOrderState.Status.EXPIRED
                state.save(update_fields=['status', 'updated_at'])
                release_order_reservation(order)
            elif state.status in (TransactionOrderState.Status.CANCELLED, TransactionOrderState.Status.EXPIRED):
                release_order_reservation(order)


def cancel_buyer_order(buyer, order_id):
    with db_transaction.atomic():
        order = get_object_or_404(AccountOrder.objects.select_for_update(), pk=order_id, user=buyer)
        state = get_order_state(order)
        if state.status == TransactionOrderState.Status.CANCELLED:
            return None
        if state.status != TransactionOrderState.Status.ACTIVE:
            return 'This order is no longer active.'
        if order.status != AccountOrder.Status.AWAITING_PAYMENT:
            return 'Only orders awaiting payment can be cancelled.'
        reservation = ProductReservation.objects.filter(order=order).first()
        if reservation is not None and reservation.is_expired:
            state.status = TransactionOrderState.Status.EXPIRED
            state.save(update_fields=['status', 'updated_at'])
            release_order_reservation(order)
            return 'Payment period has expired.'
        state.status = TransactionOrderState.Status.CANCELLED
        state.save(update_fields=['status', 'updated_at'])
        release_order_reservation(order)
        return None


def complete_buyer_order(buyer, order_id):
    with db_transaction.atomic():
        order = get_object_or_404(AccountOrder.objects.select_for_update(), pk=order_id, user=buyer)
        state = get_order_state(order)
        if (order.status == AccountOrder.Status.COMPLETED
                and state.status == TransactionOrderState.Status.COMPLETED):
            return None
        if (order.status != AccountOrder.Status.IN_TRANSIT
                or state.status != TransactionOrderState.Status.IN_TRANSIT):
            return 'Order cannot be completed yet.'
        order.status = AccountOrder.Status.COMPLETED
        order.save(update_fields=['status'])
        state.status = TransactionOrderState.Status.COMPLETED
        state.save(update_fields=['status', 'updated_at'])
        return None
