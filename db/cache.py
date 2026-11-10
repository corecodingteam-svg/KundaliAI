"""Redis chart cache.

Key: ``chart:v1:<sha256(birth data + settings + engine_version)>``, so the
key reveals nothing about the person. The cached value contains birth
details, so it is encrypted with the field cipher before it reaches Redis.
"""

from __future__ import annotations

import hashlib
import json
from typing import Protocol

from db.crypto import get_cipher
from engine import __version__ as engine_version
from engine.models import BirthInput, Chart, ChartSettings

_CONTEXT = "cache.chart"


class _Store(Protocol):
    def get(self, key: str) -> bytes | None: ...
    def set(self, key: str, value: bytes, ex: int | None = None) -> object: ...


def chart_cache_key(
    birth: BirthInput, settings: ChartSettings, version: str = engine_version
) -> str:
    """Stable cache key for a chart computation."""
    canonical = json.dumps(
        {
            "birth": birth.model_dump(mode="json"),
            "settings": settings.model_dump(mode="json"),
            "engine_version": version,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return "chart:v1:" + hashlib.sha256(canonical.encode()).hexdigest()


class ChartCache:
    """Encrypted chart cache over any Redis-like store (``redis.Redis``)."""

    def __init__(self, store: _Store, ttl_seconds: int) -> None:
        self.store = store
        self.ttl = ttl_seconds

    def get(self, birth: BirthInput, settings: ChartSettings) -> Chart | None:
        blob = self.store.get(chart_cache_key(birth, settings))
        if blob is None:
            return None
        return Chart.model_validate_json(get_cipher().decrypt(blob, _CONTEXT))

    def put(self, chart: Chart) -> None:
        key = chart_cache_key(chart.birth, chart.settings, chart.engine_version)
        self.store.set(key, get_cipher().encrypt(chart.model_dump_json(), _CONTEXT), ex=self.ttl)
