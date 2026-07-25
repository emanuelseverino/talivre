from rest_framework import serializers

from apps.accounts.models import User


class UserSerializer(serializers.ModelSerializer):
    nome_completo = serializers.CharField(
        read_only=True,
    )

    foto_url = serializers.SerializerMethodField()

    class Meta:
        model = User

        fields = [
            "id",
            "nome",
            "sobrenome",
            "nome_completo",
            "email",
            "whatsapp",
            "foto",
            "foto_url",
            "is_active",
            "date_joined",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "nome_completo",
            "foto_url",
            "is_active",
            "date_joined",
            "updated_at",
        ]

        extra_kwargs = {
            "foto": {
                "write_only": True,
                "required": False,
                "allow_null": True,
            },
        }

    def get_foto_url(self, instance: User) -> str | None:
        if not instance.foto:
            return None

        request = self.context.get("request")

        if request:
            return request.build_absolute_uri(instance.foto.url)

        return instance.foto.url

    def validate_email(self, value: str) -> str:
        email = value.strip().lower()

        queryset = User.objects.filter(email__iexact=email)

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Já existe um usuário cadastrado com este e-mail."
            )

        return email

    def validate_whatsapp(self, value: str) -> str:
        if not value:
            return value

        return value.strip()