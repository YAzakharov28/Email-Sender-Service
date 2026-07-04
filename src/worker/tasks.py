import smtplib
import time

from src.core.config import settings
from src.core.database import SessionLocalSync
from src.models import Recipient
from src.models.mailings import Mailing, MailingStatus
from src.utils.email import create_email_notification
from src.worker.celery_app import celery_app


@celery_app.task(name="src.worker.tasks.send_mailing_task")
def send_email_task(mailing_id: int):
    session = SessionLocalSync()

    try:
        mailing = session.query(Mailing).where(Mailing.id == mailing_id).first()
        if mailing is None:
            return f"Mailing {mailing_id} not found"
        mailing.status = MailingStatus.PROCESSING
        session.commit()

        recipients = (
            session.query(Recipient)
            .filter(Recipient.owner_id == mailing.author_id)
            .all()
        )
        if not recipients:
            mailing.status = MailingStatus.COMPLETED
            session.commit()
            return "No recipients"

        success_count = 0

        with smtplib.SMTP(
                settings.emailing.smtp_host,
                settings.emailing.smtp_port,
        ) as server:
            if settings.emailing.smtp_user and settings.emailing.smtp_password:
                try:
                    server.starttls()
                except smtplib.SMTPException:
                    pass
                server.login(
                    settings.emailing.smtp_user,
                    settings.emailing.smtp_password,
                )

            for recipient in recipients:
                msg = create_email_notification(
                    to_email=recipient.email,
                    subject=mailing.title,
                    text_content=mailing.text_content,
                )

                server.send_message(msg)
                success_count += 1
                time.sleep(0.3)

        mailing.status = MailingStatus.COMPLETED
        session.commit()
        return f"Mailing {mailing_id} completed. Sent {success_count} emails."

    except Exception as e:
        session.rollback()
        mailing = session.query(Mailing).filter(Mailing.id == mailing_id).first()
        if mailing:
            mailing.status = MailingStatus.FAILED
            session.commit()
        return f"Mailing {mailing_id} failed: {str(e)}"

    finally:
        session.close()
