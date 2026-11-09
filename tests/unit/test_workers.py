"""Celery wiring (runs tasks eagerly; no broker needed)."""

from engine import __version__ as engine_version
from workers.celery_app import celery_app
from workers.tasks import heartbeat


def test_heartbeat_task_runs_eagerly() -> None:
    celery_app.conf.task_always_eager = True
    try:
        result = heartbeat.delay().get(timeout=5)
    finally:
        celery_app.conf.task_always_eager = False
    assert result == {"status": "ok", "engine_version": engine_version}


def test_beat_schedule_registered() -> None:
    assert "heartbeat" in celery_app.conf.beat_schedule
