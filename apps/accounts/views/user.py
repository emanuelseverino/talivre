from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.parsers import (
    FormParser,
    JSONParser,
    MultiPartParser,
)
from rest_framework.permissions import IsAuthenticated

from apps.accounts.serializers import UserSerializer


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    parser_classes = [
        JSONParser,
        FormParser,
        MultiPartParser,
    ]

    def get_object(self):
        return self.request.user

    @extend_schema(
        tags=["Usuário"],
        summary="Consultar usuário autenticado",
    )
    def get(
        self,
        request,
        *args,
        **kwargs,
    ):
        return super().get(
            request,
            *args,
            **kwargs,
        )

    @extend_schema(
        tags=["Usuário"],
        summary="Atualizar todo o perfil",
    )
    def put(
        self,
        request,
        *args,
        **kwargs,
    ):
        return super().put(
            request,
            *args,
            **kwargs,
        )

    @extend_schema(
        tags=["Usuário"],
        summary="Atualizar parcialmente o perfil",
    )
    def patch(
        self,
        request,
        *args,
        **kwargs,
    ):
        return super().patch(
            request,
            *args,
            **kwargs,
        )