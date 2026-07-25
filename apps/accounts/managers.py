from typing import Any

from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """
    Manager responsável pela criação de usuários comuns
    e administradores sem utilizar o campo username.
    """

    use_in_migrations = True

    def normalize_email(self, email: str) -> str:
        """
        Normaliza todo o endereço de e-mail para letras minúsculas.
        """
        return email.strip().lower()

    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ):
        if not email:
            raise ValueError("O endereço de e-mail é obrigatório.")

        if not password:
            raise ValueError("A senha é obrigatória.")

        email = self.normalize_email(email)

        user = self.model(
            email=email,
            **extra_fields,
        )

        user.set_password(password)
        user.full_clean()
        user.save(using=self._db)

        return user

    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(
                "O superusuário precisa possuir is_staff=True."
            )

        if extra_fields.get("is_superuser") is not True:
            raise ValueError(
                "O superusuário precisa possuir is_superuser=True."
            )

        return self.create_user(
            email=email,
            password=password,
            **extra_fields,
        )