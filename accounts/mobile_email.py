from datetime import timedelta
from secrets import compare_digest, randbelow
from smtplib import SMTPException

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.crypto import salted_hmac
from rest_framework.exceptions import ValidationError

from .models import MobileEmailCode


EMAIL_CODE_LIFETIME = timedelta(minutes=15)
PURPOSE_LABELS = {
    MobileEmailCode.Purpose.VERIFY: 'verifikasi email',
    MobileEmailCode.Purpose.RESET: 'atur ulang password',
}


def _digest(user, purpose, code):
    value = f'{user.pk}:{user.email.casefold()}:{user.password}:{purpose}:{code}'
    return salted_hmac('gaia-mobile-email-code', value, algorithm='sha256').hexdigest()


def send_mobile_email_code(user, purpose):
    code = f'{randbelow(1_000_000):06d}'
    digest = _digest(user, purpose, code)
    MobileEmailCode.objects.update_or_create(
        user=user, purpose=purpose,
        defaults={'digest': digest, 'expires_at': timezone.now() + EMAIL_CODE_LIFETIME},
    )
    label = PURPOSE_LABELS[purpose]
    try:
        sent = send_mail(
            f'Kode {label} Gaia',
            f'Masukkan kode ini di aplikasi Gaia untuk {label}: {code}\n'
            'Kode berlaku 15 menit. Abaikan pesan ini jika kamu tidak memintanya.',
            settings.DEFAULT_FROM_EMAIL, [user.email],
        )
    except (SMTPException, OSError):
        sent = 0
    if sent != 1:
        MobileEmailCode.objects.filter(user=user, purpose=purpose, digest=digest).delete()
        return False
    return True


def consume_mobile_email_code(user, purpose, code):
    # The caller locks the user and applies the account change in the same transaction.
    challenge = MobileEmailCode.objects.select_for_update().filter(
        user=user, purpose=purpose, expires_at__gt=timezone.now(),
    ).first()
    if (not isinstance(code, str) or not code.isascii() or not code.isdecimal()
            or len(code) != 6 or challenge is None
            or not compare_digest(challenge.digest, _digest(user, purpose, code))):
        raise ValidationError({'code': 'Kode salah atau kedaluwarsa.'})
    challenge.delete()
