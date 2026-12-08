from django.conf import settings
from allauth.account.models import EmailAddress


def reserved_username(username):
    reserved = {'gaiacare', getattr(settings, 'GAIA_CARE_USERNAME', 'gaiacare').casefold()}
    return username.casefold() in reserved


def mark_email_verified(user):
    email = user.email.strip().lower()
    address = EmailAddress.objects.filter(user=user, email__iexact=email).first()
    if address is None:
        address = EmailAddress.objects.create(
            user=user, email=email,
            primary=not EmailAddress.objects.filter(user=user, primary=True).exists(),
        )
    return address.set_verified()
