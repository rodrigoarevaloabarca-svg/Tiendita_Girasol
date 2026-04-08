from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserProfile

User = get_user_model()


def validate_rut_chileno(rut: str) -> bool:
    """Valida RUT chileno verificando el dígito verificador."""
    rut = rut.replace(".", "").replace("-", "").upper()
    if len(rut) < 2 or not rut[:-1].isdigit():
        return False
    body, dv = rut[:-1], rut[-1]
    total = sum(
        int(d) * m
        for d, m in zip(reversed(body), [2, 3, 4, 5, 6, 7, 2, 3, 4, 5, 6, 7])
    )
    remainder = 11 - (total % 11)
    calculated = "0" if remainder == 11 else "K" if remainder == 10 else str(remainder)
    return dv == calculated


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True)
    tipo_cliente = serializers.ChoiceField(
        choices=UserProfile.TIPO_CLIENTE_CHOICES, default="PARTICULAR"
    )
    empresa = serializers.CharField(required=False, allow_blank=True, default="")
    rut = serializers.CharField(required=True)
    ciudad = serializers.CharField(required=True)
    direccion = serializers.CharField(required=True)
    region = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "password",
            "password2",
            "tipo_cliente",
            "empresa",
            "rut",
            "ciudad",
            "direccion",
            "region",
        ]

    def validate_rut(self, value):
        if value and not validate_rut_chileno(value):
            raise serializers.ValidationError("RUT inválido. Verifica el dígito verificador.")
        return value

    def validate(self, data):
        if data["password"] != data["password2"]:
            raise serializers.ValidationError(
                {"password2": "Las contraseñas no coinciden"}
            )
        digits = "".join(c for c in data["phone"] if c.isdigit())
        if len(digits) < 8:
            raise serializers.ValidationError(
                {"phone": "El teléfono debe tener al menos 8 dígitos"}
            )
        data["phone"] = digits
        return data

    def create(self, validated_data):
        password2 = validated_data.pop("password2")

        profile_data = {}
        for field in [
            "tipo_cliente",
            "empresa",
            "rut",
            "ciudad",
            "direccion",
            "region",
        ]:
            if field in validated_data:
                profile_data[field] = validated_data.pop(field)

        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data["first_name"],
            last_name=validated_data["last_name"],
            phone=validated_data["phone"],
        )

        if profile_data:
            UserProfile.objects.update_or_create(user=user, defaults=profile_data)

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "phone", "avatar", "role"]
        read_only_fields = ["role"]


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone", "avatar"]


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["empresa", "rut", "direccion", "ciudad", "tipo_cliente", "region"]


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            "empresa",
            "rut",
            "direccion",
            "ciudad",
            "tipo_cliente",
            "region",
            "created_at",
            "updated_at",
        ]


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True, min_length=8)
    new_password2 = serializers.CharField(write_only=True, required=True)

    def validate(self, data):
        if data["new_password"] != data["new_password2"]:
            raise serializers.ValidationError(
                {"new_password2": "Las contraseñas no coinciden"}
            )
        return data
