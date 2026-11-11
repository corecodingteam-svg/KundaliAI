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


def test_learning_jobs_scheduled_in_ist() -> None:
    """Nightly export 02:30 and weekly retraining Sunday 03:30 (Asia/Kolkata)."""
    from workers.schedule import EXPORT_TASK, RETRAIN_TASK

    sched = celery_app.conf.beat_schedule
    assert celery_app.conf.timezone == "Asia/Kolkata"
    export, retrain = sched["training-export"], sched["weekly-retrain"]
    assert export["task"] == EXPORT_TASK and retrain["task"] == RETRAIN_TASK
    assert export["schedule"].hour == {2} and export["schedule"].minute == {30}
    assert retrain["schedule"].day_of_week == {0} and retrain["schedule"].hour == {3}
    assert {EXPORT_TASK, RETRAIN_TASK} <= set(celery_app.tasks)
