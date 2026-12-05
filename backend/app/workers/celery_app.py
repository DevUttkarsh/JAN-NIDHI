from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "jan_nidhi_workers",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.sync_tasks", "app.workers.document_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    beat_schedule={
        "sync-enabled-government-connectors-6h": {
            "task": "app.workers.sync_tasks.sync_all_enabled_connectors",
            "schedule": crontab(minute=0, hour="*/6"),
        }
    },
)
