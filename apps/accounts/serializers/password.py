from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers

User = get_user_model()


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        style={
            "input_type": "password",
        },
    )

    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False,
        style={
            "input_type": "password",
        },
    )

    new_password_confirmation = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False,
        style={
            "input_type": "password",
        },
    )

    def validate_current_password(self, value: str) -> str:
        user = self.context["request"].user

        if not user.check_password(value):
            raise serializers.ValidationError(
                "A senha atual está incorreta."
            )

        return value

    def validate(self, attrs: dict) -> dict:
        user = self.context["request"].user

        current_password = attrs["current_password"]
        new_password = attrs["new_password"]
        confirmation = attrs["new_password_confirmation"]

        if new_password != confirmation:
            raise serializers.ValidationError(
                {
                    "new_password_confirmation": (
                        "A confirmação não corresponde à nova senha."
                    ),
                },
            )

        if current_password == new_password:
            raise serializers.ValidationError(
                {
                    "new_password": (
                        "A nova senha deve ser diferente da senha atual."
                    ),
                },
            )

        validate_password(
            password=new_password,
            user=user,
        )

        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user

        user.set_password(
            self.validated_data["new_password"],
        )

        user.save(
            update_fields=[
                "password",
                "updated_at",
            ],
        )

        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value: str) -> str:
        return value.strip().lower()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField(
        write_only=True,
    )

    token = serializers.CharField(
        write_only=True,
    )

    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False,
        style={
            "input_type": "password",
        },
    )

    new_password_confirmation = serializers.CharField(
        write_only=True,
        min_length=8,
        trim_whitespace=False,
        style={
            "input_type": "password",
        },
    )

    default_error_messages = {
        "invalid_link": (
            "O link de recuperação é inválido ou expirou."
        ),
    }

    def validate(self, attrs: dict) -> dict:
        try:
            user_id = force_str(
                urlsafe_base64_decode(
                    attrs["uid"],
                ),
            )

            user = User.objects.get(pk=user_id)

        except (
            TypeError,
            ValueError,
            OverflowError,
            User.DoesNotExist,
        ) as error:
            raise serializers.ValidationError(
                self.error_messages["invalid_link"],
            ) from error

        if not user.is_active:
            raise serializers.ValidationError(
                self.error_messages["invalid_link"],
            )

        if not default_token_generator.check_token(
            user=user,
            token=attrs["token"],
        ):
            raise serializers.ValidationError(
                self.error_messages["invalid_link"],
            )

        new_password = attrs["new_password"]
        confirmation = attrs["new_password_confirmation"]

        if new_password != confirmation:
            raise serializers.ValidationError(
                {
                    "new_password_confirmation": (
                        "A confirmação não corresponde à nova senha."
                    ),
                },
            )

        validate_password(
            password=new_password,
            user=user,
        )

        attrs["user"] = user

        return attrs

    def save(self, **kwargs):
        user = self.validated_data["user"]

        user.set_password(
            self.validated_data["new_password"],
        )

        user.save(
            update_fields=[
                "password",
                "updated_at",
            ],
        )

        return user