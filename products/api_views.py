from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.response import Response
from rest_framework.views import APIView

from .forms import ProductListingForm
from .models import Category, Product, ProductImage
from .serializers import ProductSerializer, ProductDetailSerializer


class IsSellerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in permissions.SAFE_METHODS or obj.seller_id == request.user.id


class ProductViewSet(viewsets.ModelViewSet):
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    serializer_class = ProductSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, IsSellerOrReadOnly)
    queryset = (
        Product.objects.filter(status=Product.Status.AVAILABLE)
        .select_related('category__parent', 'seller')
        .prefetch_related('images')
    )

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
