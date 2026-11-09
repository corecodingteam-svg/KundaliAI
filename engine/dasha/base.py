"""Shared machinery for nakshatra-based dasha systems.

All boundaries are computed in **integer microseconds** from a fixed epoch, so
sub-periods tile their parent exactly (no gaps, no overlaps, no float drift)
and results are byte-identical across runs.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from engine.models import DashaPeriod, DashaSystem, Planet

_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
_US = timedelta(microseconds=1)
US_PER_DAY = 86_400_000_000

LEVEL_NAMES = ("maha", "antar", "pratyantar", "sookshma", "prana")


def to_us(dt: datetime) -> int:
    """Aware datetime -> integer microseconds since 1970-01-01 UTC."""
    if dt.tzinfo is None:
        raise ValueError("datetime must be timezone-aware")
    return (dt - _EPOCH) // _US


def from_us(us: int) -> datetime:
    """Integer microseconds since epoch -> aware UTC datetime."""
    return _EPOCH + timedelta(microseconds=us)


@dataclass(frozen=True, slots=True)
class Lord:
    """One member of a dasha sequence."""

    name: str
    planet: Planet
    years: int


@dataclass(frozen=True, slots=True)
class DashaCycle:
    """An ordered dasha cycle (Vimshottari: 9 lords/120 y; Yogini: 8/36 y)."""

    system: DashaSystem
    lords: tuple[Lord, ...]
    max_levels: int

    @property
    def total_years(self) -> int:
        return sum(lord.years for lord in self.lords)

    def index(self, name: str) -> int:
        for i, lord in enumerate(self.lords):
            if lord.name == name:
                return i
        raise KeyError(name)

    def rotated(self, start: int) -> Iterator[Lord]:
        """Lords in cycle order starting at index ``start``."""
        n = len(self.lords)
        for k in range(n):
            yield self.lords[(start + k) % n]


def make_period(
    seq: DashaCycle, level: int, lord: Lord, path: tuple[str, ...], start_us: int, end_us: int
) -> DashaPeriod:
    """Build a DashaPeriod from integer boundaries."""
    return DashaPeriod(
        system=seq.system,
        level=level,
        lord=lord.planet,
        name=lord.name,
        path=path,
        start=from_us(start_us),
        end=from_us(end_us),
    )


def subdivide(seq: DashaCycle, parent: DashaPeriod) -> tuple[DashaPeriod, ...]:
    """Sub-periods of ``parent``: start from the parent's own lord, each lasting
    ``parent_duration * lord_years / total_years``. Boundaries use exact integer
    division of cumulative years, so the last child ends exactly at the parent end.
    """
    if parent.level >= seq.max_levels:
        raise ValueError(f"{seq.system} supports {seq.max_levels} levels")
    p_start, p_end = to_us(parent.start), to_us(parent.end)
    dur = p_end - p_start
    total = seq.total_years
    children = []
    cum = 0
    for lord in seq.rotated(seq.index(parent.name)):
        a = p_start + dur * cum // total
        cum += lord.years
        b = p_start + dur * cum // total
        children.append(make_period(seq, parent.level + 1, lord, (*parent.path, lord.name), a, b))
    return tuple(children)


def find_active(periods: Sequence[DashaPeriod], at: datetime) -> DashaPeriod:
    """The period containing ``at`` (start inclusive, end exclusive)."""
    for p in periods:
        if p.start <= at < p.end:
            return p
    raise ValueError(f"{at.isoformat()} is outside the computed dasha range")


def active_chain(
    seq: DashaCycle, top: Sequence[DashaPeriod], at: datetime, levels: int
) -> tuple[DashaPeriod, ...]:
    """Active period at each level 1..levels."""
    if not 1 <= levels <= seq.max_levels:
        raise ValueError(f"levels must be 1..{seq.max_levels}")
    chain = [find_active(top, at)]
    while len(chain) < levels:
        chain.append(find_active(subdivide(seq, chain[-1]), at))
    return tuple(chain)


def timeline(
    seq: DashaCycle,
    top: Sequence[DashaPeriod],
    levels: int,
    start: datetime,
    end: datetime,
) -> list[DashaPeriod]:
    """All periods at levels 1..levels overlapping [start, end), depth-first
    (each period followed by its own sub-periods)."""
    if not 1 <= levels <= seq.max_levels:
        raise ValueError(f"levels must be 1..{seq.max_levels}")
    if end <= start:
        return []
    out: list[DashaPeriod] = []

    def walk(periods: Sequence[DashaPeriod]) -> None:
        for p in periods:
            if p.end <= start or p.start >= end:
                continue
            out.append(p)
            if p.level < levels:
                walk(subdivide(seq, p))

    walk(top)
    return out
