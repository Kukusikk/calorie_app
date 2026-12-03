from fastapi_mail import FastMail, MessageSchema, ConnectionConfig

from app.config import SMTP_HOST, SMTP_PORT, SMTP_FROM, SMTP_FROM_NAME

# Настройка подключения к SMTP
smtp_config = ConnectionConfig(
    MAIL_USERNAME="",  # Не нужен для Mailhog
    MAIL_PASSWORD="",  # Не нужен для Mailhog
    MAIL_FROM=SMTP_FROM,
    MAIL_FROM_NAME=SMTP_FROM_NAME,
    MAIL_PORT=SMTP_PORT,
    MAIL_SERVER=SMTP_HOST,
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=False,
)

async def send_welcome_email(to_email: str, subject: str, body: str):
    """
    Отправка welcome email
    """
    message = MessageSchema(
        subject=subject,
        recipients=[to_email],
        body=body,
        subtype="plain"
    )

    fm = FastMail(smtp_config)
    await fm.send_message(message)
