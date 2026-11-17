"""Lifetime timing for the birth-chart report (engine.lifetime, ADR 0011)."""

from __future__ import annotations

from datetime import UTC, datetime
from itertools import pairwise

from engine.lifetime import lifetime
from tests.rules.helpers import BASE

AS_OF = datetime(2026, 11, 18, tzinfo=UTC)


def test_sade_sati_cycles_and_phases() -> None:
    lt = lifetime(BASE, AS_OF)
    assert 3 <= len(lt.sade_sati) <= 4  # about every 29.5 years over 100 years
    full = [c for c in lt.sade_sati if c.age_start > 0]
    for a, b in pairwise(full):
        gap = b.age_start - a.age_start
        assert 27 < gap < 32, gap
    for c in full:
        assert [p.phase for p in c.phases] == [1, 2, 3]
        assert 6.5 < c.age_end - c.age_start < 9.5  # about seven and a half years
    assert all(d.kind in ("kantaka", "ashtama") for d in lt.dhaiya)
    assert lt.current_sade_sati is None or 1 <= lt.current_sade_sati <= len(lt.sade_sati)


def test_returns_and_events() -> None:
    lt = lifetime(BASE, AS_OF)
    saturn = [e.age for e in lt.events if e.kind == "saturn_return"]
    assert len(saturn) == 3 and all(abs(b - a - 29.5) < 1.5 for a, b in pairwise(saturn))
    nodes = [e.age for e in lt.events if e.kind == "nodes_return"]
    assert all(abs(b - a - 18.6) < 1.0 for a, b in pairwise(nodes))
    starts = [e.start for e in lt.events]
    assert starts == sorted(starts)
    window = [
        e for e in lt.events if e.kind in ("antar_dasha", "jupiter_return", "eclipse_on_point")
    ]
    assert all(abs((e.start - AS_OF).days) <= 10 * 366 for e in window)
    assert any(e.kind == "maha_dasha" for e in lt.events)


def test_deterministic() -> None:
    assert lifetime(BASE, AS_OF) == lifetime(BASE, AS_OF)
