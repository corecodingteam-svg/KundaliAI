"""Celery application: workers and the Celery Beat schedule.

Worker:  ``celery -A workers.celery_app worker``
Beat:    ``celery -A workers.celery_app beat``
"""

from celery import Celery

from api.settings import get_settings

_settings = get_settings()

celery_app = Celery(
    "kundali",
    broker=_settings.redis_url,
    backend=_settings.redis_url,
    include=["workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    result_expires=3600,
    broker_connection_retry_on_startup=True,
    beat_schedule={
        # Proves beat -> broker -> worker wiring. Real schedules (generic
        # horoscopes by 22:00 IST, nightly pipeline, weekly retrain) land in
        # Stages 6 and 7.
        "heartbeat": {"task": "workers.tasks.heartbeat", "schedule": 300.0},
    },
)

app = celery_app
