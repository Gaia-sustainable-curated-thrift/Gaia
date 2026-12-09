from rest_framework import serializers


class UserProfileSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField(source='get_full_name')
    username = serializers.CharField()
    email = serializers.EmailField()
    phone = serializers.CharField(source='profile.phone')
    city = serializers.CharField(source='profile.city')
    country = serializers.CharField(source='profile.country')
    avatar_url = serializers.SerializerMethodField()
    email_verified = serializers.BooleanField(source='profile.email_verified')
    has_password = serializers.BooleanField(source='has_usable_password')

    def get_avatar_url(self, user):
        avatar = user.profile.avatar
        return self.context['request'].build_absolute_uri(avatar.url) if avatar else None


class WishlistItemSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    product_key = serializers.CharField()
    product_id = serializers.IntegerField(allow_null=True, default=None)
    title = serializers.CharField()
    condition = serializers.CharField()
    price = serializers.IntegerField()
    image_url = serializers.SerializerMethodField()

    def get_image_url(self, item):
        return self.context['request'].build_absolute_uri(item.image) if item.image else None
