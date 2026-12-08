from django.contrib.auth import SESSION_KEY as AUTH_SESSION_KEY

from .models import BasketItem, Product

SESSION_KEY = 'bag'
# Each thrift listing represents one physical item.
MAX_QUANTITY = 1


def _read(session):
    data = session.get(SESSION_KEY)
    if not isinstance(data, dict):
        data = {}
    cleaned = {}
    for key, quantity in data.items():
        key = str(key)
        if not key.isascii() or not key.isdecimal():
            continue
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            continue
        if quantity > 0:
            cleaned[str(int(key))] = min(quantity, MAX_QUANTITY)
    owner_id = session.get(AUTH_SESSION_KEY)
    if owner_id is not None:
        # Consume the guest cart once; later reads always use the account bag.
        if SESSION_KEY in session:
            from django.contrib.auth import get_user_model
            from .account_bag import merge_guest_products

            user = get_user_model().objects.filter(pk=owner_id).first()
            if user:
                merge_guest_products(user, [int(key) for key in cleaned])
            session.pop(SESSION_KEY, None)
            session.modified = True
        return {
            str(pk): 1
            for pk in BasketItem.objects.filter(user_id=owner_id).values_list('product_id', flat=True)
        }
    return cleaned


def _write(session, data):
    owner_id = session.get(AUTH_SESSION_KEY)
    if owner_id is not None:
        ids = [int(key) for key in data]
        BasketItem.objects.filter(user_id=owner_id).exclude(product_id__in=ids).delete()
        valid = Product.objects.filter(pk__in=ids, status=Product.Status.AVAILABLE).exclude(seller_id=owner_id)
        BasketItem.objects.bulk_create(
            [BasketItem(user_id=owner_id, product=product, quantity=1) for product in valid],
            ignore_conflicts=True,
        )
        session.pop(SESSION_KEY, None)
        session.modified = True
        return
    if data:
        session[SESSION_KEY] = data
    else:
        session.pop(SESSION_KEY, None)
    session.modified = True


def quantity_for(session, product_id):
    return _read(session).get(str(product_id), 0)


def add(session, product_id, quantity=1):
    data = _read(session)
    owner_id = session.get(AUTH_SESSION_KEY)
    if owner_id is not None:
        product = Product.objects.filter(pk=product_id, status=Product.Status.AVAILABLE).exclude(seller_id=owner_id).first()
        if product:
            BasketItem.objects.get_or_create(user_id=owner_id, product=product, defaults={'quantity': 1})
        return
    key = str(product_id)
    data[key] = min(data.get(key, 0) + max(1, int(quantity)), MAX_QUANTITY)
    _write(session, data)


def set_quantity(session, product_id, quantity):
    data = _read(session)
    key = str(product_id)
    quantity = int(quantity)
    if session.get(AUTH_SESSION_KEY) is not None:
        if quantity <= 0:
            BasketItem.objects.filter(user_id=session[AUTH_SESSION_KEY], product_id=product_id).delete()
        else:
            add(session, product_id)
        return
    if quantity <= 0:
        data.pop(key, None)
    else:
        data[key] = min(quantity, MAX_QUANTITY)
    _write(session, data)


def remove(session, product_id):
    data = _read(session)
    if session.get(AUTH_SESSION_KEY) is not None:
        BasketItem.objects.filter(user_id=session[AUTH_SESSION_KEY], product_id=product_id).delete()
        return
    data.pop(str(product_id), None)
    _write(session, data)


def items(session):
    data = _read(session)
    if not data:
        return []
    ids = [int(key) for key in data]
    products = (
        Product.objects
        .select_related('category')
        .prefetch_related('images')
        .filter(pk__in=ids, status=Product.Status.AVAILABLE)
    )
    # A seller can never buy their own listing, even one added before signing in.
    owner_id = session.get(AUTH_SESSION_KEY)
    if owner_id is not None:
        products = products.exclude(seller_id=owner_id)
    by_id = {str(product.pk): product for product in products}
    offer_prices = {}
    if owner_id is not None:
        from chat.services import accepted_offer_prices
        offer_prices = accepted_offer_prices(owner_id, ids)
    available = {key: quantity for key, quantity in data.items() if key in by_id}
    if data != available:
        owner_id = session.get(AUTH_SESSION_KEY)
        if owner_id is not None:
            removed_ids = [int(key) for key in data if key not in available]
            BasketItem.objects.filter(user_id=owner_id, product_id__in=removed_ids).delete()
        else:
            _write(session, available)
    result = []
    for key, quantity in data.items():
        product = by_id.get(key)
        if not product:
            continue
        price = min(offer_prices.get(product.pk, product.price), product.price)
        result.append({
            'product': product,
            'quantity': quantity,
            'line_total': price * quantity,
        })
    return result


def count(session):
    return sum(item['quantity'] for item in items(session))


def subtotal(session):
    return sum(item['line_total'] for item in items(session))
