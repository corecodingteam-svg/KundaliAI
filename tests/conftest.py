"""Shared pytest hooks."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from _pytest.terminal import TerminalReporter


@pytest.fixture(autouse=True)
def no_real_firebase(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests never use the developer's service account (.env): no call may
    reach the real Firebase project."""
    monkeypatch.setenv("KUNDALI_FIREBASE_CREDENTIALS", "")


@pytest.fixture(autouse=True)
def isolated_rate_limits() -> Iterator[None]:
    """Each test counts requests in its own in-memory store (never the
    developer's Redis, never another test's counts)."""
    from api.ratelimit import MemoryStore, set_store

    set_store(MemoryStore())
    yield
    set_store(None)


@pytest.fixture(autouse=True)
def classical_learning_state(request: pytest.FixtureRequest) -> Iterator[None]:
    """Tests use classical weights (learning.live off) without reading any
    database, unless marked ``live_learning`` (they then read their own)."""
    from learning.live import CLASSICAL_STATE, STATE_CACHE

    STATE_CACHE.invalidate()
    if request.node.get_closest_marker("live_learning"):
        yield
        STATE_CACHE.invalidate()
        return
    with STATE_CACHE.forced(CLASSICAL_STATE):
        yield


def pytest_terminal_summary(terminalreporter: TerminalReporter) -> None:
    """Make it impossible to mistake self-generated golden charts for verification."""
    from tests.golden.schema import load_cases, load_matching_cases, load_panchang_cases

    cases = load_cases()
    panchangs = load_panchang_cases()
    matches = load_matching_cases()
    if not cases:
        return
    self_gen = sum(c.self_generated for c in cases)
    independent = len(cases) - self_gen
    tr = terminalreporter
    tr.section("golden reference set (D1, vargas, dashas, panchang, matching)")
    tr.write_line(f"independent references (JHora / Drik / AstroSage): {independent}")
    tr.write_line(
        f"cases with varga signs: {sum(any(b.vargas for b in c.expected.values()) for c in cases)}, "
        f"with dasha dates: {sum(bool(c.dashas) for c in cases)}, "
        f"with Ashtakavarga: {sum(bool(c.ashtakavarga) for c in cases)}"
    )
    tr.write_line(
        f"panchang cases: {len(panchangs)} ({sum(c.self_generated for c in panchangs)} self-generated); "
        f"matching cases: {len(matches)} (independent references only)"
    )
    if self_gen:
        tr.write_line(
            f"SELF-GENERATED cases: {self_gen}. These come from Swiss Ephemeris itself and "
            "check our wrapper code only. They are NOT independent verification.",
            yellow=True,
            bold=True,
        )
