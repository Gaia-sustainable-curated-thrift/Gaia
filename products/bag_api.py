"""Token-authenticated account bag; guest product IDs are merged after login."""
from accounts.mobile_auth import MobileTokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .account_bag import account_products, add_to_account_bag, checkout_prices, merge_guest_products
from .models import BasketItem, Product
from .serializers import ProductSerializer


class BagView(APIView):
    authentication_classes = [MobileTokenAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'bag'

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response['Cache-Control'] = 'no-store'
        return response

    def get(self, request):
        products = list(account_products(request.user))
        prices = checkout_prices(request.user.pk, products)
        rows = ProductSerializer(products, many=True, context={'request': request}).data
        return Response({'items': [
            {**row, 'checkout_price': prices[product.pk]}
            for product, row in zip(products, rows)
        ]})

    def post(self, request):
        product_id = request.data.get('product_id')
        if isinstance(product_id, bool) or not isinstance(product_id, int) or product_id <= 0:
            return Response({'detail': 'A valid product_id is required.'}, status=400)
        product = Product.objects.filter(pk=product_id).first()
        if product is None:
            return Response({'detail': 'Product not found.'}, status=404)
        try:
            created = add_to_account_bag(request.user, product)
        except ValueError as error:
            return Response({'detail': str(error)}, status=400)
        return Response({'added': created, 'product_id': product.pk}, status=201 if created else 200)

    def delete(self, request):
        product_id = request.data.get('product_id')
        if isinstance(product_id, bool) or not isinstance(product_id, int) or product_id <= 0:
            return Response({'detail': 'A valid product_id is required.'}, status=400)
        BasketItem.objects.filter(user=request.user, product_id=product_id).delete()
        return Response(status=204)


class BagMergeView(BagView):
    def post(self, request):
        ids = request.data.get('product_ids')
        if (not isinstance(ids, list) or len(ids) > 100
                or any(isinstance(pk, bool) or not isinstance(pk, int) or pk <= 0 for pk in ids)):
            return Response({'detail': 'product_ids must be a list of at most 100 positive integers.'}, status=400)
        merged = merge_guest_products(request.user, ids)
        return Response({'merged_ids': [product.pk for product in merged]})
