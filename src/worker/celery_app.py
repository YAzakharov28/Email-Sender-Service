from celery import Celery

from src.core.config import settings

celery_app = Celery(
    "email_sender_worker",
    broker=settings.redis.broker_url,
    backend=settings.redis.backend_url,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Europe/Moscow",
    enable_utc=True,
)

celery_app.autodiscover_tasks(["src.worker"])