"""Celery application: workers and the Celery Beat schedule.

Worker:  ``celery -A workers.celery_app worker``
Beat:    ``celery -A workers.celery_app beat``
"""

from typing import Any

from celery import Celery
from celery.signals import setup_logging

from api.settings import get_settings
from workers.schedule import beat_schedule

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
    # Generic horoscopes (workers/schedule.py); Asia/Kolkata wall-clock.
    beat_schedule=beat_schedule(),
)


@setup_logging.connect
def _logging(**_: Any) -> None:
    """Workers log through the same scrubbing JSON pipeline as the API
    (no personal data) and report errors to Sentry when configured."""
    from api.observability import configure_logging, init_sentry
    from engine import __version__

    configure_logging(_settings.log_level, _settings.log_json)
    init_sentry(_settings.sentry_dsn, _settings.env, __version__)


app = celery_app
