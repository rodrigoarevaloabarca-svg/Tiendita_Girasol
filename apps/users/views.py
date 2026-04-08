from django.conf import settings
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    UserUpdateSerializer,
    ProfileSerializer,
    ChangePasswordSerializer,
    UserProfileSerializer,
)
from .models import UserProfile, CustomUser


def _set_auth_cookies(response, access_token, refresh_token):
    """Setea cookies JWT respetando la config AUTH_COOKIE_SECURE de SIMPLE_JWT."""
    secure = settings.SIMPLE_JWT.get("AUTH_COOKIE_SECURE", False)
    response.set_cookie(
        key="access_token",
        value=str(access_token),
        httponly=True,
        samesite="Lax",
        secure=secure,
        max_age=900,
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=str(refresh_token),
        httponly=True,
        samesite="Lax",
        secure=secure,
        max_age=604800,
        path="/",
    )


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        from django.http import JsonResponse

        response = JsonResponse(
            {"user": UserSerializer(user).data, "message": "Registro exitoso"},
        )
        _set_auth_cookies(response, refresh.access_token, refresh)
        return response


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]
        user = authenticate(email=email, password=password)
        if not user:
            return Response(
                {"error": "Credenciales inválidas"}, status=status.HTTP_401_UNAUTHORIZED
            )
        if not user.is_active:
            return Response(
                {"error": "Cuenta desactivada"}, status=status.HTTP_403_FORBIDDEN
            )
        refresh = RefreshToken.for_user(user)
        from django.http import JsonResponse

        response = JsonResponse(
            {"user": UserSerializer(user).data, "message": "Login exitoso"}
        )
        _set_auth_cookies(response, refresh.access_token, refresh)
        return response


class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        # Inyectar el refresh token desde la cookie si no viene en el body
        if "refresh" not in request.data and "refresh_token" in request.COOKIES:
            request.data["refresh"] = request.COOKIES["refresh_token"]
        response = super().post(request, *args, **kwargs)
        if "access" in response.data and "refresh" in response.data:
            _set_auth_cookies(response, response.data["access"], response.data["refresh"])
        return response


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return UserUpdateSerializer
        return UserSerializer

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)
        instance = self.get_object()

        profile_data = {}
        for field in [
            "empresa",
            "ciudad",
            "direccion",
            "tipo_cliente",
            "rut",
            "region",
        ]:
            if field in request.data:
                profile_data[field] = request.data[field]

        if profile_data:
            UserProfile.objects.update_or_create(user=instance, defaults=profile_data)

        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)


class ChangePasswordView(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"old_password": "Contraseña actual incorrecta"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"message": "Contraseña actualizada correctamente"})


class AvatarUploadView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, *args, **kwargs):
        user = request.user
        if "avatar" not in request.FILES:
            return Response(
                {"error": "No se proporcionó archivo"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        avatar = request.FILES["avatar"]
        if avatar.size > 2 * 1024 * 1024:
            return Response(
                {"error": "La imagen no debe superar 2MB"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.avatar = avatar
        user.save()
        return Response(UserSerializer(user).data)


class LogoutView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        from django.http import JsonResponse

        refresh_token = request.COOKIES.get("refresh_token")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass  # token ya expirado o inválido

        response = JsonResponse({"message": "Sesion cerrada correctamente"})
        response.delete_cookie("access_token", path="/")
        response.delete_cookie("refresh_token", path="/")
        return response


class UserDetailView(generics.RetrieveAPIView):
    queryset = CustomUser.objects.select_related("profile")
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        data = serializer.data

        if hasattr(instance, "profile") and instance.profile:
            profile_serializer = UserProfileSerializer(instance.profile)
            data["profile"] = profile_serializer.data

        return Response(data)
