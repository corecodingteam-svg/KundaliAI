"""Monthly feature rows: one row per (person, month) from the birth month to
the month before the snapshot date.

Columns (all computed by the unchanged engine from the pseudonymised
snapshot: UTC birth instant, district-rounded place):

* ``training_id``, ``month`` (first day), ``month_idx``
* ``age`` (years at mid-month) and ``gender``: **base-rate baseline only**,
  never fed to the timing model
* Vimshottari ``maha_/antar_/pratyantar_`` lord (0-8, PLANETS order), the
  house it occupies (``*_house``), its strength 0-1 (``*_strength``,
  dignity/combustion/Navamsa as rules.findings) and the houses it rules
  (``*_rules_h1`` .. ``*_rules_h12``)
* strength indicators: ``lagna_lord_strength``, ``moon_strength``
* transits of Jupiter, Saturn, Rahu, Ketu, Mars at mid-month: house from
  the Moon (``*_from_moon``) and from the Lagna (``*_from_lagna``), the
  planet's own Bhinnashtakavarga bindus in the transited sign (``*_bav``;
  -1 for the nodes, which have none) and the Sarvashtakavarga (``*_sav``)
* ``active_rules`` / ``active_strengths``: non-cancelled rules whose
  activation window (Maha or Antar) overlaps the month
* ``label_<family>`` (1 if an event of the family, day or month precision,
  falls in the month) and ``mask_<family>`` (False outside the family's age
  range and in the year of a year-precision event of that family, which
  cannot be placed in a month)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from functools import lru_cache

import polars as pl

from engine.chart import build_chart, sign_distance
from engine.dasha.vimshottari import sub_periods, vimshottari
from engine.models import BirthInput, Chart, DashaPeriod, Planet
from engine.strength.ashtakavarga import ashtakavarga
from engine.transits import transit_positions
from learning.config import LearningConfig, load_learning_config
from rules.context import Context
from rules.findings import build_findings, planet_strength
from rules.models import ChartFindings

PLANETS = (
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.MERCURY,
    Planet.JUPITER,
    Planet.VENUS,
    Planet.SATURN,
    Planet.RAHU,
    Planet.KETU,
)
PLANET_CODE = {p: i for i, p in enumerate(PLANETS)}
TRANSIT_PLANETS = (Planet.JUPITER, Planet.SATURN, Planet.RAHU, Planet.KETU, Planet.MARS)
LEVELS = ("maha", "antar", "pratyantar")
CATEGORICAL = (
    "maha_lord",
    "antar_lord",
    "pratyantar_lord",
    *(f"{p.value}_from_{r}" for p in TRANSIT_PLANETS for r in ("moon", "lagna")),
)


def month_index(d: date | datetime) -> int:
    return d.year * 12 + d.month - 1


def month_start(idx: int) -> date:
    return date(idx // 12, idx % 12 + 1, 1)


def month_mid(idx: int) -> datetime:
    return datetime(idx // 12, idx % 12 + 1, 15, 12, tzinfo=UTC)


@lru_cache(maxsize=8192)
def transit_signs(idx: int) -> dict[Planet, int]:
    """Sidereal sign (Lahiri, mean node) of each graha at mid-month (shared)."""
    return {t.planet: t.sign for t in transit_positions(month_mid(idx))}


@dataclass
class PersonChart:
    """Everything computed once per person."""

    training_id: str
    birth: datetime
    gender: str
    chart: Chart
    findings: ChartFindings
    pratyantars: list[DashaPeriod]
    strength: dict[Planet, float]
    ruled: dict[Planet, frozenset[int]]
    bav: dict[Planet, tuple[int, ...]]
    sav: tuple[int, ...]
    # rule id -> list of (first month idx, last month idx, level)
    windows: dict[str, list[tuple[int, int, str]]] = field(default_factory=dict)
    rule_strength: dict[str, float] = field(default_factory=dict)

    @property
    def birth_month(self) -> int:
        return month_index(self.birth)


def person_chart(
    training_id: str, birth_utc: datetime, lat: float, lng: float, gender: str = "undisclosed"
) -> PersonChart:
    b = birth_utc.astimezone(UTC)
    chart = build_chart(
        BirthInput(
            local_date=b.date(),
            local_time=b.time().replace(tzinfo=None),
            tz_name="UTC",
            latitude=lat,
            longitude=lng,
        )
    )
    findings = build_findings(chart)
    ctx = Context(chart)
    pratyantars = [
        pr
        for m in vimshottari(chart).periods
        for a in sub_periods(m)
        for pr in sub_periods(a)
        if pr.end > b
    ]
    av = ashtakavarga(chart)
    pc = PersonChart(
        training_id=training_id,
        birth=b,
        gender=gender,
        chart=chart,
        findings=findings,
        pratyantars=pratyantars,
        strength={p: planet_strength(ctx, p) for p in PLANETS},
        ruled={p: frozenset(h.number for h in chart.houses if h.lord == p) for p in PLANETS},
        bav=dict(av.bhinnashtakavarga),
        sav=av.sarvashtakavarga,
    )
    for r in findings.active:
        if r.cancelled:
            continue
        pc.rule_strength[r.rule_id] = r.strength
        pc.windows[r.rule_id] = [
            (month_index(w.start), month_index(w.end), w.level) for w in r.activation
        ]
    return pc


def _age(birth: datetime, idx: int) -> float:
    return round((month_mid(idx) - birth).total_seconds() / (365.25 * 86400), 3)


def person_rows(
    pc: PersonChart,
    as_of: date,
    events: list[tuple[str, date, str]],
    cfg: LearningConfig | None = None,
) -> dict[str, list[object]]:
    """Columns for one person. ``events``: (family, date, precision)."""
    cfg = cfg or load_learning_config()
    fams = list(cfg.event_families)
    first, last = pc.birth_month + 1, month_index(as_of) - 1
    cols: dict[str, list[object]] = {}

    def put(k: str, v: object) -> None:
        cols.setdefault(k, []).append(v)

    labels = {(f, (d.year, d.month)) for f, d, prec in events if prec != "year"}
    year_only = {(f, d.year) for f, d, prec in events if prec == "year"}
    lagna, moon = pc.chart.lagna.sign, pc.chart.planet(Planet.MOON).sign
    lagna_lord = pc.chart.houses[0].lord
    ptr = 0
    prs = pc.pratyantars
    for idx in range(first, last + 1):
        mid = month_mid(idx)
        while ptr < len(prs) - 1 and prs[ptr].end <= mid:
            ptr += 1
        path = prs[ptr].path
        age = _age(pc.birth, idx)
        put("training_id", pc.training_id)
        put("month", month_start(idx))
        put("month_idx", idx)
        put("age", age)
        put("gender", pc.gender)
        for lvl, name in zip(LEVELS, path, strict=False):
            lord = Planet(name)
            put(f"{lvl}_lord", PLANET_CODE[lord])
            put(f"{lvl}_house", pc.chart.planet(lord).house)
            put(f"{lvl}_strength", round(pc.strength[lord], 4))
            for h in range(1, 13):
                put(f"{lvl}_rules_h{h}", int(h in pc.ruled[lord]))
        put("lagna_lord_strength", round(pc.strength[lagna_lord], 4))
        put("moon_strength", round(pc.strength[Planet.MOON], 4))
        signs = transit_signs(idx)
        for p in TRANSIT_PLANETS:
            s = signs[p]
            put(f"{p.value}_from_moon", sign_distance(moon, s))
            put(f"{p.value}_from_lagna", sign_distance(lagna, s))
            put(f"{p.value}_bav", pc.bav[p][s - 1] if p in pc.bav else -1)
            put(f"{p.value}_sav", pc.sav[s - 1])
        active = sorted(
            rid for rid, ws in pc.windows.items() if any(a <= idx <= b for a, b, _ in ws)
        )
        put("active_rules", active)
        put("active_strengths", [pc.rule_strength[r] for r in active])
        y, m = idx // 12, idx % 12 + 1
        for f in fams:
            fam = cfg.event_families[f]
            put(f"label_{f}", int((f, (y, m)) in labels))
            put(
                f"mask_{f}",
                fam.min_age <= age <= fam.max_age and (f, y) not in year_only,
            )
    return cols


def build_features(
    charts: list[PersonChart],
    events: pl.DataFrame,
    as_of: date,
    cfg: LearningConfig | None = None,
) -> pl.DataFrame:
    """Feature rows for every person (events: snapshot events table)."""
    cfg = cfg or load_learning_config()
    by_person: dict[str, list[tuple[str, date, str]]] = {}
    for r in events.filter(pl.col("family").is_not_null()).iter_rows(named=True):
        by_person.setdefault(r["training_id"], []).append(
            (r["family"], r["event_date"], r["precision"])
        )
    frames = []
    for pc in charts:
        cols = person_rows(pc, as_of, by_person.get(pc.training_id, []), cfg)
        if cols:
            frames.append(
                pl.DataFrame(
                    cols,
                    schema_overrides={
                        "active_rules": pl.List(pl.Utf8),
                        "active_strengths": pl.List(pl.Float64),
                    },
                )
            )
    return pl.concat(frames, how="vertical") if frames else pl.DataFrame()


def charts_from_snapshot(persons: pl.DataFrame) -> list[PersonChart]:
    return [
        person_chart(r["training_id"], r["birth_utc"], r["lat"], r["lng"], r["gender"])
        for r in persons.sort("training_id").iter_rows(named=True)
    ]
