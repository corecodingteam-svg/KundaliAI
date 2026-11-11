"""Rate limiting in Redis: abuse protection only (generous limits).

Fixed one-minute windows per client IP (middleware), per user (after
authentication) and a tighter per-user bucket for expensive operations
(questions, matching, PNG images). Keys hold a SHA-256 of the IP or uid,
never the raw value, and expire after the window. If Redis is unreachable
the limiter fails open (logged once per minute): availability matters more
than a perfect count for a private app.
"""

from __future__ import annotations

import hashlib
import logging
import time
from typing import Any, Protocol

from api.problems import ApiError
from api.settings import get_settings

logger = logging.getLogger(__name__)
WINDOW = 60


class _Store(Protocol):
    def pipeline(self) -> Any: ...


_store: Any = None
_store_checked_at = 0.0
_warned_at = 0.0


def set_store(store: Any) -> None:
    """Use this Redis-like store (tests inject an in-memory one; None resets)."""
    global _store, _store_checked_at  # noqa: PLW0603
    _store = store
    _store_checked_at = time.monotonic() if store is not None else 0.0


def _redis() -> Any:
    global _store, _store_checked_at  # noqa: PLW0603
    if _store is not None:
        return _store
    now = time.monotonic()
    if now - _store_checked_at < WINDOW:  # don't retry a dead Redis on every call
        return None
    _store_checked_at = now
    import redis

    try:
        client = redis.Redis.from_url(get_settings().redis_url, socket_timeout=0.25)
        client.ping()
    except redis.exceptions.RedisError:
        _warn()
        return None
    _store = client
    return client


def _warn() -> None:
    global _warned_at  # noqa: PLW0603
    if time.monotonic() - _warned_at > WINDOW:
        _warned_at = time.monotonic()
        logger.warning("rate limiter: redis unavailable, failing open")


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:32]


def hit(bucket: str, ident: str, limit: int, now: float | None = None) -> None:
    """Count one request; 429 ``rate_limited`` with Retry-After over the limit."""
    s = get_settings()
    if not s.rate_limit_enabled or limit <= 0:
        return
    store = _redis()
    if store is None:
        return
    t = time.time() if now is None else now
    window = int(t // WINDOW)
    key = f"rl:{bucket}:{_digest(ident)}:{window}"
    try:
        pipe = store.pipeline()
        pipe.incr(key)
        pipe.expire(key, WINDOW + 5)
        count = int(pipe.execute()[0])
    except Exception:
        _warn()
        set_store(None)
        return
    if count > limit:
        retry = max(1, int((window + 1) * WINDOW - t))
        raise ApiError(429, "rate_limited", headers={"Retry-After": str(retry)})


def limit_ip(ip: str) -> None:
    hit("ip", ip, get_settings().rate_limit_ip_per_minute)


def limit_user(uid: str) -> None:
    hit("user", uid, get_settings().rate_limit_user_per_minute)


def limit_heavy(uid: str) -> None:
    hit("heavy", uid, get_settings().rate_limit_heavy_per_minute)


class MemoryStore:
    """In-memory stand-in for Redis (tests, and a single-process fallback)."""

    def __init__(self) -> None:
        self.counts: dict[str, int] = {}

    def pipeline(self) -> _Pipe:
        return _Pipe(self)


class _Pipe:
    def __init__(self, store: MemoryStore) -> None:
        self.store = store
        self.ops: list[tuple[str, str]] = []

    def incr(self, key: str) -> _Pipe:
        self.ops.append(("incr", key))
        return self

    def expire(self, key: str, seconds: int) -> _Pipe:
        self.ops.append(("expire", key))
        return self

    def execute(self) -> list[int]:
        out = []
        for op, key in self.ops:
            if op == "incr":
                self.store.counts[key] = self.store.counts.get(key, 0) + 1
                out.append(self.store.counts[key])
            else:
                out.append(1)
        return out
