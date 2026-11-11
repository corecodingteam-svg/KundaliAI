"""Celery tasks: heartbeat, generic horoscope generation and its watchdog,
nightly training export and weekly retraining (Stage 7, shadow mode)."""

from __future__ import annotations

import logging
from datetime import date, datetime
from typing import Any

from engine import __version__ as engine_version
from workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="workers.tasks.heartbeat")
def heartbeat() -> dict[str, str]:
    """Liveness task scheduled by beat; returns the engine version."""
    logger.info("heartbeat engine_version=%s", engine_version)
    return {"status": "ok", "engine_version": engine_version}


def _deps() -> tuple[Any, list[str], Any]:
    import redis

    from api.deps import active_model_version, active_ruleset_version, active_template_version
    from api.settings import get_settings
    from content.i18n import catalog
    from horoscope.service import versions

    s = get_settings()
    langs = [c for c, m in catalog().languages().items() if m.status == "launched"]
    v = versions(active_ruleset_version(), active_template_version(), active_model_version())
    return redis.Redis.from_url(s.redis_url), langs, v


def _save(h: Any) -> None:
    from db.repositories import HoroscopeRepo
    from db.session import session_scope

    with session_scope() as session:
        HoroscopeRepo(session).save(h)


def _today_ist(now: datetime) -> date:
    from horoscope.periods import IST

    return now.astimezone(IST).date()


@celery_app.task(
    name="workers.tasks.generate_generic",
    autoretry_for=(Exception,),
    retry_backoff=60,
    retry_backoff_max=600,
    max_retries=5,
    acks_late=True,
)
def generate_generic(kind: str, start: str | None = None) -> dict[str, Any]:
    """Generate all signs × launch languages for the next ``kind`` period
    (or the period containing ``start``). Idempotent."""
    from datetime import UTC

    from horoscope.periods import period_for
    from workers.generation import generate_set
    from workers.schedule import target_period

    now = datetime.now(UTC)
    store, langs, v = _deps()
    period = (
        period_for(kind, date.fromisoformat(start))  # type: ignore[arg-type]
        if start
        else target_period(kind, _today_ist(now))  # type: ignore[arg-type]
    )
    from api.services import live_weights

    rep = generate_set(period, langs, v, store, now, save=_save, cfg=live_weights()[0])
    return rep.__dict__


@celery_app.task(name="workers.tasks.check_generic_complete")
def check_generic_complete() -> dict[str, Any]:
    """23:00 IST: every job due today must have produced all signs × languages."""
    from datetime import UTC

    from workers.generation import check_complete
    from workers.schedule import jobs_due, target_period

    now = datetime.now(UTC)
    today = _today_ist(now)
    store, langs, v = _deps()
    periods = [target_period(k, today) for k in jobs_due(today)]
    missing = check_complete(periods, langs, v, store)
    return {"checked": [p.kind for p in periods], "missing": len(missing)}


# ---------------------------------------------------------------- learning (shadow)


def _training_root() -> Any:
    from pathlib import Path

    from api.settings import get_settings

    return Path(get_settings().data_dir) / "training"


@celery_app.task(name="workers.tasks.training_export", acks_late=True)
def training_export() -> dict[str, Any]:
    """Nightly: consented, pseudonymised Parquet snapshot + validation report."""
    from datetime import UTC

    from api.settings import get_settings
    from db.session import session_scope
    from learning.pipeline import export, prune_snapshots

    today = _today_ist(datetime.now(UTC))
    with session_scope() as session:
        snap = export(session, _training_root(), today)
    removed = prune_snapshots(_training_root(), today, get_settings().deletion_backup_days)
    logger.info(
        "training export snapshot=%s people=%d pruned=%d",
        snap.snapshot_id, snap.persons.height, len(removed),
    )  # fmt: skip
    return {"snapshot": snap.snapshot_id, "people": snap.persons.height, "pruned": removed}


@celery_app.task(name="workers.tasks.weekly_retrain", acks_late=True, time_limit=6 * 3600)
def weekly_retrain() -> dict[str, Any]:
    """Weekly: export, retrain, compare with baselines, register shadow
    models, report. Never promotes and never switches learning.live."""
    from datetime import UTC

    from api.settings import get_settings
    from db.session import session_scope
    from learning.retrain import run_weekly

    with session_scope() as session:
        report = run_weekly(
            session,
            _training_root(),
            _today_ist(datetime.now(UTC)),
            get_settings().mlflow_tracking_uri,
        )
    return {
        "recommendation": report["recommendation"],
        "models": report.get("model_versions", {}),
        "promotable": report["promotable"],
    }
