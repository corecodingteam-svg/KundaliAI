"""Generic horoscope generation (used by the Celery tasks; testable alone).

Idempotent: a horoscope already in the cache for the same sign, period,
language and versions is skipped, and the database row is unique on the
same identity. Generic horoscopes are public, so they are cached in
plain JSON (no birth data).
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol

from horoscope.config import ScoringConfig
from horoscope.models import Horoscope, Versions
from horoscope.periods import Period
from horoscope.service import HoroscopeCache, cache_key, generic_horoscope

logger = logging.getLogger(__name__)
SIGNS = tuple(range(1, 13))
METRIC_INCOMPLETE = "metrics:horoscope_generation_incomplete_total"
METRIC_LAST = "metrics:horoscope_generation_last_incomplete"
METRIC_GENERATED = "metrics:horoscope_generated_total"


class Store(Protocol):
    def get(self, key: str) -> bytes | None: ...
    def set(self, key: str, value: bytes, ex: int | None = None) -> object: ...
    def incrby(self, key: str, amount: int = 1) -> object: ...


def generic_key(sign: int, period: Period, lang: str, v: Versions) -> str:
    return cache_key(f"sign:{sign}", period.kind, period.start, lang, v)


@dataclass
class Report:
    kind: str
    start: str
    generated: int = 0
    skipped: int = 0
    seconds: float = 0.0
    missing: list[str] = field(default_factory=list)


def generate_set(
    period: Period,
    langs: Iterable[str],
    v: Versions,
    store: Store,
    now: datetime,
    save: Callable[[Horoscope], object] | None = None,
    cfg: ScoringConfig | None = None,
) -> Report:
    """All 12 signs × ``langs`` for ``period``; skips what is already cached."""
    cache = HoroscopeCache(store)
    rep = Report(period.kind, period.start.isoformat())
    t0 = time.perf_counter()
    for lang in langs:
        for sign in SIGNS:
            key = generic_key(sign, period, lang, v)
            if store.get(key) is not None:
                rep.skipped += 1
                continue
            h = generic_horoscope(sign, period.kind, period.start, lang, v, cfg=cfg)
            if save is not None:
                save(h)
            cache.put(key, h, now, encrypted=False)
            rep.generated += 1
    rep.seconds = round(time.perf_counter() - t0, 3)
    if rep.generated:
        store.incrby(METRIC_GENERATED, rep.generated)
    logger.info(
        "generic horoscopes period=%s start=%s generated=%d skipped=%d seconds=%.1f",
        rep.kind, rep.start, rep.generated, rep.skipped, rep.seconds,
    )  # fmt: skip
    return rep


def check_complete(
    periods: Iterable[Period], langs: Iterable[str], v: Versions, store: Store
) -> list[str]:
    """Missing (period:start:sign:lang) entries; logs an error and bumps the
    ``horoscope_generation_incomplete_total`` metric when any are missing."""
    missing = [
        f"{p.kind}:{p.start.isoformat()}:{sign}:{lang}"
        for p in periods
        for lang in langs
        for sign in SIGNS
        if store.get(generic_key(sign, p, lang, v)) is None
    ]
    if missing:
        logger.error(
            "generic horoscope generation incomplete at 23:00 IST: %d missing (first: %s)",
            len(missing), missing[0],
        )  # fmt: skip
        store.incrby(METRIC_INCOMPLETE, 1)
        store.set(METRIC_LAST, json.dumps(missing[:50]).encode())
    return missing
