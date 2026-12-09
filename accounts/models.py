from django.conf import settings
from django.db import models
from .avatars import avatar_upload_path
from .avatar_storage import avatar_storage


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to=avatar_upload_path, storage=avatar_storage, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    verification_sent_at = models.DateTimeField(null=True, blank=True)

    @property
    def email_verified(self):
        from allauth.account.models import EmailAddress
        return EmailAddress.objects.filter(user_id=self.user_id, email__iexact=self.user.email, verified=True).exists()


class WishlistItem(models.Model):
    """Saved listing snapshot, ready for integration with the listing module."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlist_items')
    product_key = models.CharField(max_length=100)
    title = models.CharField(max_length=200)
    condition = models.CharField(max_length=80, blank=True)
    price = models.PositiveIntegerField()
    image = models.CharField(max_length=300, blank=True)
    removed = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'product_key'], name='unique_user_wishlist_product')]


class CheckoutPayment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'
        CANCELLED = 'cancelled', 'Cancelled'
        EXPIRED = 'expired', 'Expired'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='checkout_payments',
    )
    reference = models.CharField(max_length=40, unique=True)
    payment_method = models.CharField(max_length=80)
    total = models.PositiveIntegerField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']

    def __str__(self):
        return self.reference


class AccountOrder(models.Model):
    """Read-only order snapshot, pending integration with the marketplace module."""
    class Status(models.TextChoices):
        IN_TRANSIT = 'in_transit', 'In transit'
        COMPLETED = 'completed', 'Completed'
        AWAITING_PAYMENT = 'awaiting_payment', 'Awaiting payment'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='account_orders')
    payment_batch = models.ForeignKey(
        CheckoutPayment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
    )
    # Nullable for historical snapshots; new checkout records both links.
    product = models.ForeignKey('products.Product', on_delete=models.SET_NULL, null=True, blank=True, related_name='purchase_orders')
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='sales_orders')
    number = models.CharField(max_length=40, unique=True)
    date = models.DateField()
    status = models.CharField(max_length=30, choices=Status.choices)
    title = models.CharField(max_length=200)
    condition = models.CharField(max_length=80, blank=True)
    image = models.CharField(max_length=300, blank=True)
    subtotal = models.PositiveIntegerField()
    shipping = models.PositiveIntegerField(default=0)
    recipient = models.CharField(max_length=150)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField()
    courier = models.CharField(max_length=80, blank=True)
    tracking_number = models.CharField(max_length=100, blank=True)
    status_note = models.CharField(max_length=300, blank=True)
    payment_method = models.CharField(max_length=80, default='Bank transfer')

    @property
    def total(self):
        return self.subtotal + self.shipping

    class Meta:
        ordering = ['-date', '-pk']


class AccountRateLimit(models.Model):
    """Shared authentication throttle buckets; keys contain only SHA-256 digests."""
    key = models.CharField(max_length=64, primary_key=True)
    count = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(db_index=True)


class MobileDeletionCode(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64)
    expires_at = models.DateTimeField()


class MobileEmailCode(models.Model):
    class Purpose(models.TextChoices):
        VERIFY = 'verify', 'Verify email'
        RESET = 'reset', 'Reset password'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    purpose = models.CharField(max_length=6, choices=Purpose.choices)
    digest = models.CharField(max_length=64)
    expires_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'purpose'], name='unique_mobile_email_code')
        ]


class MobileSession(models.Model):
    digest = models.CharField(max_length=64, primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    expires_at = models.DateTimeField()
    password_stamp = models.CharField(max_length=64)
