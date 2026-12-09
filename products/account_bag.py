"""Account-owned bag operations shared by web and mobile integrations."""
from django.db import transaction

from .models import BasketItem, Product


def checkout_prices(buyer_id, products):
    from chat.services import accepted_offer_prices

    products = list(products)
    offers = accepted_offer_prices(buyer_id, [product.pk for product in products]) if buyer_id else {}
    return {product.pk: min(offers.get(product.pk, product.price), product.price)
            for product in products}


def account_products(user):
    """Return purchasable products in the user's bag, newest first."""
    return (
        Product.objects.filter(
            basket_items__user=user,
            status=Product.Status.AVAILABLE,
        )
        .exclude(seller=user)
        .select_related('category', 'seller')
        .prefetch_related('images')
        .order_by('-basket_items__added_at', '-pk')
    )


@transaction.atomic
def add_to_account_bag(user, product):
    if not product.is_purchasable:
        raise ValueError('This item is no longer available.')
    if product.seller_id == user.pk:
        raise ValueError('You cannot buy your own listing.')
    _, created = BasketItem.objects.get_or_create(
        user=user, product=product, defaults={'quantity': 1}
    )
    return created


@transaction.atomic
def merge_guest_products(user, product_ids):
    """Merge existing eligible guest items into an account, without duplicates."""
    products = list(
        Product.objects.filter(pk__in=product_ids, status=Product.Status.AVAILABLE)
        .exclude(seller=user)
    )
    BasketItem.objects.bulk_create(
        [BasketItem(user=user, product=product, quantity=1) for product in products],
        ignore_conflicts=True,
    )
    return products
