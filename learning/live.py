"""Which learned weights are in force: the ``learning.live`` admin flag, the
live model and the shadow model (pure Python; the API and workers import it).

* flag off (default): live responses use the classical weights
  (scoring_v1.yaml and rule base weights); ``model_version`` = ``none``.
* flag on and a model with status ``live``: responses use its weights and
  report its id as ``model_version``.
* the newest ``shadow`` model scores every stored prediction alongside the
  live result (``predictions.shadow``).

The state is read from the database at most every ``ttl`` seconds per
process. Any database error falls back to classical weights (logged), so
learning can never take the API down.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from learning.shadow import Weights

logger = logging.getLogger(__name__)

WEIGHTS_MODEL = "weights"  # rule weights + horoscope factor weights
TIMING_MODEL = "timing"  # LightGBM event timing (reported, not used live)
CLASSICAL = "none"


@dataclass(frozen=True)
class LearningState:
    """Weights in force: admin rule edits (``/v1/admin/rules``, a ruleset
    version in the database) and the live/shadow learned models."""

    live_flag: bool
    live: Weights | None  # set only when the flag is on and a live model exists
    shadow: Weights | None
    admin_version: str | None = None  # current ruleset version row, if synced
    admin_overrides: dict[str, Any] | None = None  # rule id -> rules.findings.Override

    @property
    def model_version(self) -> str:
        return self.live.model_version if self.live is not None else CLASSICAL


CLASSICAL_STATE = LearningState(live_flag=False, live=None, shadow=None)


def read_state(session: Any) -> LearningState:
    """Current state from the registry (db.repositories.LearningRepo)."""
    from db.repositories import LearningRepo

    repo = LearningRepo(session)
    flag = repo.learning_live()
    live_row = repo.latest("live", WEIGHTS_MODEL) if flag else None
    shadow_row = repo.latest("shadow", WEIGHTS_MODEL)
    admin_version, admin_overrides = _admin_rules(session)
    return LearningState(
        live_flag=flag,
        live=Weights.from_params(live_row.id, live_row.params) if live_row else None,
        shadow=Weights.from_params(shadow_row.id, shadow_row.params) if shadow_row else None,
        admin_version=admin_version,
        admin_overrides=admin_overrides,
    )


def _admin_rules(session: Any) -> tuple[str | None, dict[str, Any] | None]:
    """Admin rule edits, only while some rule differs from the library
    (disabled or reweighted); otherwise the rules library is used as is."""
    from db.repositories import RuleRepo
    from rules.findings import Override

    repo = RuleRepo(session)
    current = repo.current_version()
    if current is None or not any(
        not r.enabled or r.current_weight != r.base_weight for r in repo.list()
    ):
        return None, None
    overrides = {
        rid: Override(enabled=bool(v["enabled"]), weight=float(v["weight"]))
        for rid, v in current.snapshot.items()
    }
    return current.id, overrides


class StateCache:
    """Per-process cache of the learning state (thread-safe)."""

    def __init__(self, ttl: float = 30.0, clock: Callable[[], float] = time.monotonic) -> None:
        self.ttl = ttl
        self.clock = clock
        self._lock = threading.Lock()
        self._value: LearningState | None = None
        self._at = 0.0
        self._forced: LearningState | None = None

    @contextmanager
    def forced(self, state: LearningState) -> Iterator[None]:
        """Use ``state`` without reading the database (OpenAPI examples, tests)."""
        with self._lock:
            before, self._forced = self._forced, state
        try:
            yield
        finally:
            with self._lock:
                self._forced = before

    def get(self, loader: Callable[[], LearningState]) -> LearningState:
        with self._lock:
            if self._forced is not None:
                return self._forced
            now = self.clock()
            if self._value is not None and now - self._at < self.ttl:
                return self._value
            try:
                value = loader()
            except Exception as exc:  # DB down: classical weights, never an error
                logger.warning(
                    "learning state unavailable (%s); using classical weights", type(exc).__name__
                )
                value = CLASSICAL_STATE
            self._value, self._at = value, now
            return value

    def invalidate(self) -> None:
        with self._lock:
            self._value = None


STATE_CACHE = StateCache()
