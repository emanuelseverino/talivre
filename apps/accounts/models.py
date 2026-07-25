import uuid
from pathlib import Path

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.validators import FileExtensionValidator, RegexValidator
from django.db import models

from .managers import UserManager


def user_photo_upload_path(instance: "User", filename: str) -> str:
    """
    Cria um caminho único para a foto do usuário.

    Exemplo:
    users/550e8400-e29b-41d4-a716-446655440000/profile.jpg
    """
    extension = Path(filename).suffix.lower()

    return f"users/{instance.id}/profile{extension}"


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    nome = models.CharField(
        verbose_name="nome",
        max_length=100,
    )

    sobrenome = models.CharField(
        verbose_name="sobrenome",
        max_length=100,
    )

    email = models.EmailField(
        verbose_name="e-mail",
        unique=True,
        db_index=True,
    )

    whatsapp = models.CharField(
        verbose_name="WhatsApp",
        max_length=20,
        blank=True,
        validators=[
            RegexValidator(
                regex=r"^\+?[0-9]{10,15}$",
                message=(
                    "Informe um WhatsApp válido contendo entre "
                    "10 e 15 números."
                ),
            ),
        ],
    )

    foto = models.ImageField(
        verbose_name="foto",
        upload_to=user_photo_upload_path,
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=[
                    "jpg",
                    "jpeg",
                    "png",
                    "webp",
                ],
            ),
        ],
    )

    is_active = models.BooleanField(
        verbose_name="ativo",
        default=True,
    )

    is_staff = models.BooleanField(
        verbose_name="membro da equipe",
        default=False,
    )

    date_joined = models.DateTimeField(
        verbose_name="data de cadastro",
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        verbose_name="última atualização",
        auto_now=True,
    )

    objects = UserManager()

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = [
        "nome",
        "sobrenome",
    ]

    class Meta:
        verbose_name = "usuário"
        verbose_name_plural = "usuários"
        ordering = ["-date_joined"]
        indexes = [
            models.Index(
                fields=["email"],
                name="accounts_user_email_idx",
            ),
            models.Index(
                fields=["is_active"],
                name="accounts_user_active_idx",
            ),
        ]

    def __str__(self) -> str:
        return self.email

    @property
    def nome_completo(self) -> str:
        return f"{self.nome} {self.sobrenome}".strip()

    def save(self, *args, **kwargs) -> None:
        self.email = self.email.strip().lower()

        if self.whatsapp:
            self.whatsapp = self.whatsapp.strip()

        super().save(*args, **kwargs)