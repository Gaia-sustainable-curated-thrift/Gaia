from datetime import timedelta
from hashlib import sha256
from secrets import compare_digest, token_urlsafe

from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import MobileSession


TOKEN_LIFETIME = timedelta(days=30)
TOKEN_PREFIX = 'm1_'


def token_digest(key):
    return sha256(key.encode()).hexdigest()


def issue_mobile_session(user):
    key = TOKEN_PREFIX + token_urlsafe(32)
    now = timezone.now()
    MobileSession.objects.filter(user=user, expires_at__lte=now).delete()
    MobileSession.objects.create(
        digest=token_digest(key), user=user, expires_at=now + TOKEN_LIFETIME,
        password_stamp=user.get_session_auth_hash(),
    )
    return key


class MobileTokenAuthentication(TokenAuthentication):
    def authenticate_credentials(self, key):
        if not key.startswith(TOKEN_PREFIX):
            user, session = super().authenticate_credentials(key)
            if session.created + TOKEN_LIFETIME <= timezone.now():
                raise AuthenticationFailed('Sesi berakhir. Silakan masuk lagi.')
            return user, session

        session = MobileSession.objects.select_related('user').filter(
            pk=token_digest(key), expires_at__gt=timezone.now(), user__is_active=True,
        ).first()
        if session is None or not compare_digest(
            session.password_stamp, session.user.get_session_auth_hash(),
        ):
            raise AuthenticationFailed('Sesi berakhir. Silakan masuk lagi.')
        return session.user, session
