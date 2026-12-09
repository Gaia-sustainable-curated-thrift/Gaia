import logging

from django.db import transaction
from rest_framework import filters, permissions, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.authentication import SessionAuthentication
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.mobile_auth import MobileTokenAuthentication

from .forms import ProductListingForm
from .models import Category, Product, ProductImage
from .serializers import ProductSerializer, ProductDetailSerializer


class IsSellerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in permissions.SAFE_METHODS or obj.seller_id == request.user.id


logger = logging.getLogger(__name__)


class ProductAnonThrottle(AnonRateThrottle):
    """Batas permintaan per IP untuk tamu. Hanya berlaku untuk API Product."""
    scope = 'product_anon'
    THROTTLE_RATES = {'product_anon': '300/minute'}


class ProductUserThrottle(UserRateThrottle):
    """Batas permintaan per akun yang login. Hanya berlaku untuk API Product."""
    scope = 'product_user'
    THROTTLE_RATES = {'product_user': '600/minute'}


def product_exception_handler(exc, context):
    """Kesalahan tak terduga tetap dijawab sebagai JSON, bukan halaman HTML.

    Error yang sudah dikenal DRF (400, 401, 403, 404, 429, ...) dibiarkan apa adanya
    supaya format yang dibaca Flutter tidak berubah.
    """
    response = drf_exception_handler(exc, context)
    if response is not None:
        return response
    logger.exception('Kesalahan tak terduga di API Product', exc_info=exc)
    return Response(
        {'detail': 'Terjadi kesalahan pada server. Coba lagi nanti.', 'status_code': 500},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


class OptInPagination(PageNumberPagination):
    """Halaman hanya dipakai kalau klien meminta ?page= atau ?page_size=.

    Tanpa parameter itu respons tetap berupa list lengkap, jadi web dan versi
    mobile lama yang belum mengenal pagination tidak rusak.
    """
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 50

    def paginate_queryset(self, queryset, request, view=None):
        if 'page' not in request.query_params and 'page_size' not in request.query_params:
            return None
        return super().paginate_queryset(queryset, request, view)


def _int_param(params, name):
    raw = params.get(name)
    if raw in (None, ''):
        return None
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ValidationError({name: ['Harus berupa angka bulat.']})
    if value < 0:
        raise ValidationError({name: ['Tidak boleh negatif.']})
    return value


class ProductViewSet(viewsets.ModelViewSet):
    authentication_classes = [MobileTokenAuthentication, SessionAuthentication]
    serializer_class = ProductSerializer
    pagination_class = OptInPagination
    throttle_classes = [ProductAnonThrottle, ProductUserThrottle]

    def get_exception_handler(self):
        return product_exception_handler

    # ?search=silk  ?ordering=price / -price / -created_at
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = (
        'title', 'description', 'style_tags', 'category__name', 'category__parent__name',
    )
    ordering_fields = ('price', 'created_at')
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, IsSellerOrReadOnly)
    queryset = (
        Product.objects.filter(status=Product.Status.AVAILABLE)
        .select_related('category__parent', 'seller')
        .prefetch_related('images')
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != 'list':
            return queryset
        # Penyaringan dilakukan di database supaya klien tidak perlu mengunduh seluruh katalog.
        params = self.request.query_params
        category = _int_param(params, 'category')
        if category is not None:
            queryset = queryset.filter(category_id=category)
        department = params.get('department', '').strip()
        if department:
            queryset = queryset.filter(category__parent__name__iexact=department)
        conditions = [c for c in params.get('condition', '').split(',') if c]
        if conditions:
            valid = set(Product.Condition.values)
            unknown = [c for c in conditions if c not in valid]
            if unknown:
                raise ValidationError({'condition': [f'Pilihan tidak valid: {", ".join(unknown)}.']})
            queryset = queryset.filter(condition__in=conditions)
        min_price = _int_param(params, 'min_price')
        max_price = _int_param(params, 'max_price')
        if min_price is not None and max_price is not None and min_price > max_price:
            raise ValidationError({'min_price': ['Tidak boleh lebih besar dari max_price.']})
        if min_price is not None:
            queryset = queryset.filter(price__gte=min_price)
        if max_price is not None:
            queryset = queryset.filter(price__lte=max_price)
        return queryset

    def get_serializer_class(self):
        return ProductDetailSerializer if self.action == 'retrieve' else ProductSerializer

    def create(self, request, *args, **kwargs):
        if not (request.content_type or '').startswith('multipart/form-data'):
            return super().create(request, *args, **kwargs)
        form = ProductListingForm(request.POST, request.FILES)
        if not form.is_valid():
            return Response(form.errors.get_json_data(), status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            for index, photo in enumerate(form.cleaned_data['photos']):
                ProductImage.objects.create(
                    product=product, image=photo, is_primary=index == 0, order=index,
                )
        serializer = self.get_serializer(product)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)

    def perform_destroy(self, instance):
        instance.soft_delete()


class ProductCategoriesView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        categories = Category.objects.filter(parent__isnull=False).select_related('parent').order_by('parent__name', 'name')
        return Response([
            {'id': category.pk, 'name': category.name, 'department': category.parent.name}
            for category in categories
        ])
