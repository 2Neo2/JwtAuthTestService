from auth.models import User
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.contrib.auth.models import AnonymousUser


class JWTAuthMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.user = AnonymousUser()

        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return

        token = auth_header.split(' ')[1]
        try:
            access_token = AccessToken(token)
            user_id = access_token.payload.get('user_id')
            if user_id:
                user = User.objects.get(id=user_id, is_active=True)
                request.user = user
        except (InvalidToken, TokenError, User.DoesNotExist):
            pass