from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
import logging

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={
        "max_retries": 3,
    },
)
def send_password_reset_email(
    self,
    email: str,
    nome: str,
    reset_url: str,
) -> None:
    subject = "Recuperação de senha"

    message = (
        f"Olá, {nome}.\n\n"
        "Recebemos uma solicitação para redefinir sua senha.\n\n"
        f"Acesse o link abaixo:\n{reset_url}\n\n"
        "Se você não solicitou essa alteração, ignore esta mensagem."
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[
            email,
        ],
        fail_silently=False,
    )

def test_celery_task(self, first_number: int, second_number: int) -> int:
    result = first_number + second_number

    logger.info(
        "Tarefa Celery executada. Resultado: %s",
        result,
    )

    return result