"""Celery tasks: heartbeat, generic horoscope generation and its watchdog."""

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

    from api.deps import active_ruleset_version, active_template_version
    from api.settings import get_settings
    from content.i18n import catalog
    from horoscope.service import versions

    s = get_settings()
    langs = [c for c, m in catalog().languages().items() if m.status == "launched"]
    v = versions(active_ruleset_version(), active_template_version(), s.model_version)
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
    rep = generate_set(period, langs, v, store, now, save=_save)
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
