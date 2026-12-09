import uuid
from datetime import timedelta

from django.db import IntegrityError, transaction as db_transaction
from django.utils import timezone

from rest_framework import permissions, status, viewsets
from accounts.mobile_auth import MobileTokenAuthentication
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import AccountOrder
from products.models import BasketItem, Product

from .api_serializers import TransactionSerializer
from .forms import PaymentMethodForm, ShippingAddressForm
from .models import ProductReservation, TransactionOrderState
from .views import expire_reservations


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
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


class CheckoutAPIView(APIView):
    authentication_classes = (MobileTokenAuthentication,)
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        # Validasi alamat dan metode pembayaran.
        address_form = ShippingAddressForm(data=request.data)
        payment_form = PaymentMethodForm(data=request.data)

        if not address_form.is_valid() or not payment_form.is_valid():
            return Response(
                {
                    'address_errors': {
                        key: [str(error) for error in errors]
                        for key, errors in address_form.errors.items()
                    },
                    'payment_errors': {
                        key: [str(error) for error in errors]
                        for key, errors in payment_form.errors.items()
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # product_ids bersifat opsional.
        # Jika tidak dikirim, semua produk dalam Bag akan di-checkout.
        requested_ids = request.data.get('product_ids')

        if requested_ids is not None:
            if (
                not isinstance(requested_ids, list)
                or not requested_ids
                or len(requested_ids) > 100
                or any(type(value) is not int or value <= 0
                       for value in requested_ids)
                or len(requested_ids) != len(set(requested_ids))
            ):
                return Response(
                    {'error': 'product_ids must be a non-empty list of unique positive integers.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # Proses reservasi yang sudah kedaluwarsa.
        expire_reservations()

        address = address_form.cleaned_data
        payment_method = payment_form.cleaned_data['payment_method']
        payment_labels = dict(PaymentMethodForm.PAYMENT_CHOICES)

        try:
            with db_transaction.atomic():
                # Kunci Bag milik pengguna agar tidak berubah selama checkout.
                bag_items = list(
                    BasketItem.objects
                    .select_for_update()
                    .filter(user=request.user)
                    .select_related('product', 'product__seller')
                    .order_by('pk')
                )

                if requested_ids is not None:
                    bag_map = {
                        item.product_id: item for item in bag_items
                    }

                    if any(product_id not in bag_map for product_id in requested_ids):
                        return Response(
                            {'error': 'Some selected products are not in your bag.'},
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    bag_items = [
                        bag_map[product_id] for product_id in requested_ids
                    ]

                if not bag_items:
                    return Response(
                        {'error': 'Your bag is empty.'},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                if any(item.quantity != 1 for item in bag_items):
                    return Response(
                        {'error': 'Each thrift product can only be purchased once.'},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                product_ids = [item.product_id for item in bag_items]

                # Kunci produk dan validasi ketersediaannya.
                products = {
                    product.pk: product
                    for product in Product.objects
                    .select_for_update()
                    .filter(pk__in=product_ids)
                }

                for product_id in product_ids:
                    product = products.get(product_id)

                    if product is None or not product.is_purchasable:
                        return Response(
                            {'error': 'A product is no longer available.'},
                            status=status.HTTP_409_CONFLICT,
                        )

                    reservation = ProductReservation.objects.filter(
                        product=product
                    ).first()

                    if reservation and not reservation.is_expired:
                        return Response(
                            {'error': 'A product is currently reserved.'},
                            status=status.HTTP_409_CONFLICT,
                        )

                # Bersihkan reservasi lama yang sudah kedaluwarsa.
                ProductReservation.objects.filter(
                    product_id__in=product_ids,
                    expires_at__lte=timezone.now(),
                ).delete()

                from accounts.models import CheckoutPayment

                batch = uuid.uuid4().hex[:10].upper()
                payment_batch = CheckoutPayment.objects.create(
                    user=request.user,
                    reference=batch,
                    payment_method=payment_labels[payment_method],
                    total=sum(products[product_id].price for product_id in product_ids),
                )
                created_orders = []

                for index, product_id in enumerate(product_ids, start=1):
                    product = products[product_id]
                    image = product.primary_image

                    order = AccountOrder.objects.create(
                        user=request.user,
                        product=product,
                        seller=product.seller,
                        payment_batch=payment_batch,
                        number=f'G-{batch}-{index:02d}',
                        date=timezone.localdate(),
                        status=AccountOrder.Status.AWAITING_PAYMENT,
                        title=product.title,
                        condition=product.get_condition_display(),
                        image=image.image.url if image else '',
                        subtotal=product.price,
                        shipping=0,
                        recipient=address['recipient'],
                        phone=address['phone'],
                        address=(
                            f"{address['address']}, "
                            f"{address['city']}, "
                            f"{address['postal_code']}, "
                            f"{address['country']}"
                        ),
                        payment_method=payment_labels[payment_method],
                    )

                    TransactionOrderState.objects.create(
                        order=order,
                        status=TransactionOrderState.Status.ACTIVE,
                    )

                    ProductReservation.objects.create(
                        product=product,
                        order=order,
                        expires_at=timezone.now() + timedelta(minutes=15),
                    )

                    product.status = Product.Status.SOLD
                    product.save(update_fields=['status'])

                    created_orders.append(order)

                # Hapus hanya produk yang berhasil di-checkout.
                BasketItem.objects.filter(
                    user=request.user,
                    product_id__in=product_ids,
                ).delete()

            serializer = TransactionSerializer(
                created_orders,
                many=True,
                context={'request': request},
            )

            return Response(
                {
                    'message': 'Checkout successful.',
                    'orders': serializer.data,
                },
                status=status.HTTP_201_CREATED,
            )

        except IntegrityError:
            return Response(
                {'error': 'Checkout could not be completed. Please try again.'},
                status=status.HTTP_409_CONFLICT,
            )
