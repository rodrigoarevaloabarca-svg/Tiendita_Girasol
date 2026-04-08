from django.contrib.auth import get_user_model
from django.contrib.auth.backends import BaseBackend
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed


class JWTAuthenticationBackend(BaseBackend):
    def authenticate(self, request=None, **kwargs):
        return None

    def get_user(self, user_id):
        User = get_user_model()
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None


class JWTSessionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            access_token = request.COOKIES.get("access_token")
            if access_token:
                try:
                    jwt_auth = JWTAuthentication()
                    validated_token = jwt_auth.get_validated_token(access_token)
                    user = jwt_auth.get_user(validated_token)
                    if user and user.is_active:
                        request.user = user
                except (InvalidToken, AuthenticationFailed):
                    pass

        response = self.get_response(request)
        return response
