from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
)
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from apps.accounts.serializers.user import UserSerializer


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False,
        style={
            "input_type": "password",
        },
    )

    password_confirmation = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False,
        style={
            "input_type": "password",
        },
    )

    class Meta:
        model = User

        fields = [
            "nome",
            "sobrenome",
            "email",
            "whatsapp",
            "foto",
            "password",
            "password_confirmation",
        ]

        extra_kwargs = {
            "foto": {
                "required": False,
                "allow_null": True,
            },
            "whatsapp": {
                "required": False,
                "allow_blank": True,
            },
        }

    def validate_email(self, value: str) -> str:
        email = value.strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                "Já existe um usuário cadastrado com este e-mail."
            )

        return email

    def validate(self, attrs: dict) -> dict:
        password = attrs.get("password")
        confirmation = attrs.get("password_confirmation")

        if password != confirmation:
            raise serializers.ValidationError(
                {
                    "password_confirmation": (
                        "A confirmação da senha não corresponde à senha."
                    ),
                },
            )

        temporary_user = User(
            nome=attrs.get("nome", ""),
            sobrenome=attrs.get("sobrenome", ""),
            email=attrs.get("email", ""),
            whatsapp=attrs.get("whatsapp", ""),
        )

        validate_password(
            password=password,
            user=temporary_user,
        )

        return attrs

    @transaction.atomic
    def create(self, validated_data: dict) -> User:
        validated_data.pop("password_confirmation")

        password = validated_data.pop("password")

        return User.objects.create_user(
            password=password,
            **validated_data,
        )


class LoginSerializer(TokenObtainPairSerializer):
    """
    Login com e-mail e senha.

    Como USERNAME_FIELD = "email", o Simple JWT
    utiliza automaticamente o campo email.
    """

    default_error_messages = {
        "no_active_account": (
            "E-mail ou senha inválidos."
        ),
    }

    def validate(self, attrs: dict) -> dict:
        attrs["email"] = attrs.get("email", "").strip().lower()

        data = super().validate(attrs)

        data["user"] = UserSerializer(
            self.user,
            context=self.context,
        ).data

        return data


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )

    def validate_refresh(self, value: str) -> str:
        try:
            RefreshToken(value)
        except Exception as error:
            raise serializers.ValidationError(
                "Refresh token inválido ou expirado."
            ) from error

        return value

    def save(self, **kwargs) -> None:
        refresh_token = self.validated_data["refresh"]

        token = RefreshToken(refresh_token)
        token.blacklist()


class LoginCredentialsSerializer(serializers.Serializer):
    """
    Serializer opcional para documentação explícita.
    """

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )

    def validate(self, attrs: dict) -> dict:
        email = attrs["email"].strip().lower()
        password = attrs["password"]

        user = authenticate(
            request=self.context.get("request"),
            email=email,
            password=password,
        )

        if user is None:
            raise serializers.ValidationError(
                "E-mail ou senha inválidos."
            )

        if not user.is_active:
            raise serializers.ValidationError(
                "Esta conta está desativada."
            )

        attrs["user"] = user

        return attrs