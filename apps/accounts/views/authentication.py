from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.accounts.serializers import (
    LoginSerializer,
    LogoutSerializer,
    RegisterSerializer,
    UserSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Autenticação"],
        summary="Cadastrar usuário",
        responses={
            201: UserSerializer,
        },
    )
    @transaction.atomic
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

        user = serializer.save()

        user_data = UserSerializer(
            user,
            context={
                "request": request,
            },
        ).data

        return Response(
            {
                "detail": "Usuário cadastrado com sucesso.",
                "user": user_data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Autenticação"],
        summary="Entrar com e-mail e senha",
    )
    def post(
        self,
        request: Request,
        *args,
        **kwargs,
    ) -> Response:
        return super().post(
            request,
            *args,
            **kwargs,
        )


class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Autenticação"],
        summary="Encerrar sessão",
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
                "detail": "Logout realizado com sucesso.",
            },
            status=status.HTTP_200_OK,
        )