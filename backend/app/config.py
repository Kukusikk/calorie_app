import os

# SMTP настройки
SMTP_HOST = os.getenv("SMTP_HOST", "mailhog")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))
SMTP_FROM = os.getenv("SMTP_FROM", "noreply@calorie-app.com")
SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "Calorie App")
