"""Celery tasks."""

import logging

from engine import __version__ as engine_version
from workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="workers.tasks.heartbeat")
def heartbeat() -> dict[str, str]:
    """Liveness task scheduled by beat; returns the engine version."""
    logger.info("heartbeat engine_version=%s", engine_version)
    return {"status": "ok", "engine_version": engine_version}
