from rest_framework import serializers
from django.db.models import Avg, Count

from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    department = serializers.SerializerMethodField()
    seller_name = serializers.CharField(source='seller.username', read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            'id', 'title', 'slug', 'description', 'price', 'category',
            'category_name', 'department', 'condition', 'style_tags', 'status',
            'seller_name', 'image_url', 'created_at',
        )
        read_only_fields = (
            'id', 'slug', 'status', 'seller_name', 'image_url', 'created_at',
        )

    def get_department(self, product):
        category = product.category
        return category.parent.name if category and category.parent else None

    def get_image_url(self, product):
        image = product.primary_image
        if not image:
            return None
        request = self.context.get('request')
        url = image.image.url
        return request.build_absolute_uri(url) if request else url


class ProductDetailSerializer(ProductSerializer):
    seller_id = serializers.IntegerField(read_only=True)
    seller_average_rating = serializers.SerializerMethodField()
    seller_review_count = serializers.SerializerMethodField()
    wishlist_count = serializers.SerializerMethodField()

    class Meta(ProductSerializer.Meta):
        fields = ProductSerializer.Meta.fields + (
            'seller_id', 'seller_average_rating', 'seller_review_count', 'wishlist_count',
        )

    def _seller_summary(self, product):
        if not hasattr(self, '_summary') or self._summary_seller_id != product.seller_id:
            from reviews.models import Review
            self._summary_seller_id = product.seller_id
            self._summary = Review.objects.filter(seller_id=product.seller_id).aggregate(
                average=Avg('rating'), count=Count('pk'),
            )
        return self._summary

    def get_seller_average_rating(self, product):
        return self._seller_summary(product)['average']

    def get_seller_review_count(self, product):
        return self._seller_summary(product)['count']

    def get_wishlist_count(self, product):
        from accounts.models import WishlistItem
        return WishlistItem.objects.filter(product_key=product.slug, removed=False).count()
