from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.accounts.serializers import (
    ChangePasswordSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
)
from apps.accounts.tasks import send_password_reset_email

User = get_user_model()


class ChangePasswordView(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Senha"],
        summary="Alterar senha do usuário autenticado",
    )
    def post(
        self,
        request: Request,
        *args,
        **kwargs,
    ) -> Response:
        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        serializer.save()

        return Response(
            {
                "detail": "Senha alterada com sucesso.",
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetRequestView(generics.GenericAPIView):
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Senha"],
        summary="Solicitar recuperação de senha",
    )
    def post(
        self,
        request: Request,
        *args,
        **kwargs,
    ) -> Response:
        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        email = serializer.validated_data["email"]

        user = User.objects.filter(
            email__iexact=email,
            is_active=True,
        ).first()

        if user:
            uid = urlsafe_base64_encode(
                force_bytes(user.pk),
            )

            token = default_token_generator.make_token(
                user,
            )

            frontend_url = settings.FRONTEND_RESET_PASSWORD_URL.rstrip(
                "/",
            )

            reset_url = (
                f"{frontend_url}"
                f"?uid={uid}"
                f"&token={token}"
            )

            transaction.on_commit(
                lambda: send_password_reset_email.delay(
                    email=user.email,
                    nome=user.nome,
                    reset_url=reset_url,
                ),
            )

        return Response(
            {
                "detail": (
                    "Se o e-mail estiver cadastrado, "
                    "as instruções de recuperação serão enviadas."
                ),
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(generics.GenericAPIView):
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Senha"],
        summary="Confirmar recuperação e definir nova senha",
    )
    def post(
        self,
        request: Request,
        *args,
        **kwargs,
    ) -> Response:
        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        serializer.save()

        return Response(
            {
                "detail": "Senha redefinida com sucesso.",
            },
            status=status.HTTP_200_OK,
        )