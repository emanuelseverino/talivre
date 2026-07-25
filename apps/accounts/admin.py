from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = [
        "-date_joined",
    ]

    list_display = [
        "email",
        "nome",
        "sobrenome",
        "whatsapp",
        "is_active",
        "is_staff",
        "date_joined",
    ]

    list_filter = [
        "is_active",
        "is_staff",
        "is_superuser",
        "date_joined",
    ]

    search_fields = [
        "email",
        "nome",
        "sobrenome",
        "whatsapp",
    ]

    readonly_fields = [
        "id",
        "last_login",
        "date_joined",
        "updated_at",
    ]

    fieldsets = (
        (
            "Identificação",
            {
                "fields": (
                    "id",
                    "email",
                    "password",
                ),
            },
        ),
        (
            "Dados pessoais",
            {
                "fields": (
                    "nome",
                    "sobrenome",
                    "whatsapp",
                    "foto",
                ),
            },
        ),
        (
            "Permissões",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            "Datas",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                    "updated_at",
                ),
            },
        ),
    )

    add_fieldsets = (
        (
            "Criar usuário",
            {
                "classes": (
                    "wide",
                ),
                "fields": (
                    "email",
                    "nome",
                    "sobrenome",
                    "whatsapp",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )