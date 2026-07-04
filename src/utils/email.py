from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from src.core.config import settings


def create_email_notification(
        to_email: str,
        subject: str,
        text_content: str,
) -> MIMEMultipart:
    msg = MIMEMultipart()
    msg["From"] = f"{settings.app_name} <{settings.emailing.smtp_user}>"
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(MIMEText(text_content, "plain", "utf-8"))
    return msg
