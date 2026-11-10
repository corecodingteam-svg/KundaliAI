"""Period scoring: 0-100 per life area for a natal chart (personal) or a
Moon sign (generic, Chandra Lagna, transits only).

Factors (weights in horoscope/config/scoring_v1.yaml, ADR 0007):

* **transit_moon / transit_lagna**: gochar of the nine grahas counted from
  the natal Moon (and Lagna), favourable or not by classical house tables,
  averaged over every day of the period and routed to life areas by house
  and karakatva;
* **bindus**: Bhinnashtakavarga bindus of the sign each of the seven
  planets transits (personal);
* **dasha**: Maha / Antar / Pratyantar lords running in the period, by
  strength, lordship and placement (personal);
* **rules**: yogas and doshas whose activation windows overlap the period
  (personal; routine lordship/placement rules act through the dasha factor);
* **events**: Sade Sati phase / Dhaiya, retrogrades, eclipses and
  Chandrashtama days;
* **varshphal** (personal yearly): Muntha house and gochar from the annual
  (solar return) Lagna.

Every contribution is kept with a factor id (``gochar.jupiter``,
``dasha.1.saturn``, ``rule.yoga.gaja_kesari`` ...) so predictions can cite
what produced them. Pure and deterministic: no clock, no I/O beyond the
ephemeris.
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache

from engine.chart import nakshatra_pada, sign_distance, sign_of
from engine.constants import TITHI_KEYS as _TITHI_KEYS
from engine.dasha.vimshottari import current_periods, vimshottari
from engine.models import (
    Ayanamsa,
    Chart,
    Eclipse,
    Ingress,
    NodeType,
    Planet,
    SaturnPhase,
    Station,
)
from engine.strength.ashtakavarga import ashtakavarga
from engine.transits import (
    SADE_SATI_PHASES,
    DailyTable,
    daily_positions,
    eclipses,
    ingress_dates,
    saturn_periods,
    stations,
)
from engine.varshphal import annual_chart, muntha_sign, varsha_containing
from horoscope.config import PLANET_KEYS, ScoringConfig, load_config
from horoscope.periods import IST, Period
from rules.context import Context
from rules.findings import NATURE_SIGN, planet_strength
from rules.models import LIFE_AREAS, ChartFindings, Msg

SEVEN = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
DUSTHANA = {6, 8, 12}
KENDRA = {1, 4, 7, 10}
TRIKONA = {1, 5, 9}
ROUTINE_FAMILIES = {"lordship", "placement"}
RETRO_PLANETS = ("mercury", "venus", "mars", "jupiter", "saturn")
_DAY_HOUR_UTC = 0.5  # positions at 00:30 UTC = 06:00 IST (around sunrise in India)


# ---------------------------------------------------------------- results


@dataclass(frozen=True)
class Event:
    """A special event in the period (ordered by date)."""

    kind: str  # sade_sati | dhaiya | retrograde | direct | eclipse | ingress
    on: date | None
    planet: str | None = None
    sign: int | None = None
    detail: str | None = None  # phase number, dhaiya kind, eclipse kind


@dataclass(frozen=True)
class KeyDay:
    """Best or most challenging day for a life area, with its reasons."""

    on: date
    area: str
    kind: str  # best | challenging
    reasons: tuple[Msg, ...]


@dataclass
class AreaResult:
    area: str
    score: int
    raw: float
    contributions: dict[str, float] = field(default_factory=dict)

    def drivers(self, sign: int, limit: int = 4) -> list[str]:
        """Factor ids pushing in direction ``sign`` (+1 / -1), strongest first."""
        items = [(k, v) for k, v in self.contributions.items() if v * sign > 0]
        items.sort(key=lambda kv: (-abs(kv[1]), kv[0]))
        return [k for k, _ in items[:limit]]


@dataclass(frozen=True)
class VarshInfo:
    solar_return: datetime
    next_return: datetime
    years: int
    annual_lagna: int
    muntha_sign: int
    muntha_house: int


@dataclass
class PeriodScore:
    period: Period
    moon_sign: int
    areas: dict[str, AreaResult]
    overall: int
    events: list[Event]
    key_days: list[KeyDay]
    best_day: date
    best_day_signs: dict[str, int]  # transit sign of each planet on best_day
    dasha: list[tuple[int, str]]  # (level, lord) at mid-period
    varshphal: VarshInfo | None
    scoring_version: str


@dataclass(frozen=True)
class Subject:
    """What is scored: a Moon sign (generic) or a natal chart (personal)."""

    moon_sign: int
    chart: Chart | None = None
    findings: ChartFindings | None = None
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI
    node_type: NodeType = NodeType.MEAN

    @staticmethod
    def generic(sign: int) -> Subject:
        return Subject(moon_sign=sign)

    @staticmethod
    def personal(chart: Chart, findings: ChartFindings) -> Subject:
        return Subject(
            moon_sign=chart.planet(Planet.MOON).sign,
            chart=chart,
            findings=findings,
            ayanamsa=chart.settings.ayanamsa,
            node_type=chart.settings.node_type,
        )


# ---------------------------------------------------------------- shared per-period data


@dataclass(frozen=True)
class _Sky:
    """Sky data for a period, shared by every subject (cached)."""

    table: DailyTable
    stations: tuple[Station, ...]
    eclipses: tuple[Eclipse, ...]
    ingresses: tuple[Ingress, ...]


def _utc(d: date) -> datetime:
    return datetime.combine(d, time(0), tzinfo=IST).astimezone(UTC)


@lru_cache(maxsize=256)
def _month_events(
    year: int, month: int, ayanamsa: Ayanamsa, node_type: NodeType
) -> tuple[tuple[Station, ...], tuple[Eclipse, ...], tuple[Ingress, ...]]:
    """Stations, eclipses and ingresses in one calendar month (IST dates),
    cached: the unit shared by every period and subject."""
    first = date(year, month, 1)
    nxt = (first + timedelta(days=32)).replace(day=1)
    t0, t1 = _utc(first), _utc(nxt)
    st: list[Station] = []
    for p in RETRO_PLANETS:
        st += stations(Planet(p), t0, t1, ayanamsa)
    ing: list[Ingress] = []
    for p in ("sun", "mars", "mercury", "venus", "jupiter", "saturn", "rahu"):
        ing += ingress_dates(Planet(p), t0, t1, ayanamsa, node_type)
    return tuple(st), eclipses(t0, t1, ayanamsa), tuple(ing)


@lru_cache(maxsize=64)
def sky(start: date, end: date, ayanamsa: Ayanamsa, node_type: NodeType) -> _Sky:
    """Daily positions, stations, eclipses and ingresses for [start, end]."""
    days = (end - start).days + 1
    t0, t1 = _utc(start), _utc(end + timedelta(days=1))
    st: list[Station] = []
    ec: list[Eclipse] = []
    ing: list[Ingress] = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        a, b, c = _month_events(y, m, ayanamsa, node_type)
        st += [x for x in a if t0 <= x.at < t1]
        ec += [x for x in b if t0 <= x.maximum < t1]
        ing += [x for x in c if t0 <= x.at < t1]
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return _Sky(
        table=daily_positions(start, days, ayanamsa, node_type, _DAY_HOUR_UTC),
        stations=tuple(sorted(st, key=lambda s: (s.at, s.planet.value))),
        eclipses=tuple(sorted(ec, key=lambda e: e.maximum)),
        ingresses=tuple(sorted(ing, key=lambda i: (i.at, i.planet.value))),
    )


_SATURN_BLOCK_YEARS = 20


@lru_cache(maxsize=128)
def _saturn_block(moon_sign: int, block: int, ayanamsa: Ayanamsa) -> tuple[SaturnPhase, ...]:
    """Sade Sati / Dhaiya periods for a Moon sign around a 20-year block
    (with a full Saturn cycle of margin either side), cached."""
    start = datetime(block - 32, 1, 1, tzinfo=UTC)
    end = datetime(block + _SATURN_BLOCK_YEARS + 32, 1, 1, tzinfo=UTC)
    return saturn_periods(moon_sign, start, end, ayanamsa)


def saturn_state(
    moon_sign: int, at: datetime, saturn_sign: int, ayanamsa: Ayanamsa
) -> tuple[int | None, str | None]:
    """(Sade Sati phase or None, Dhaiya kind or None) at ``at``; same
    definitions as engine.transits.saturn_status, from cached periods."""
    block = at.year - at.year % _SATURN_BLOCK_YEARS
    periods = _saturn_block(moon_sign, block, ayanamsa)
    active = any(
        p.kind == "sade_sati" and p.phase is None and p.start <= at < p.end for p in periods
    )
    phase = SADE_SATI_PHASES.get(sign_distance(moon_sign, saturn_sign)) if active else None
    dh = next(
        (p.kind for p in periods if p.kind in ("kantaka", "ashtama") and p.start <= at < p.end),
        None,
    )
    return phase, dh


# ---------------------------------------------------------------- factors


class _Acc:
    """Contributions per area and factor id."""

    def __init__(self) -> None:
        self.c: dict[str, dict[str, float]] = {a: defaultdict(float) for a in LIFE_AREAS}

    def add(self, area: str, factor: str, value: float) -> None:
        if value:
            self.c[area][factor] += value


def _gochar(
    acc: _Acc, cfg: ScoringConfig, s: _Sky, ref_sign: int, prefix: str, weight: float, kind: str
) -> None:
    """Transit favourability counted from ``ref_sign``, averaged over days."""
    if not weight:
        return
    pw = cfg.transit_planet_weight[kind]
    total = sum(pw.values()) or 1.0
    n = len(s.table.dates)
    for p in PLANET_KEYS:
        w = pw[p]
        if not w:
            continue
        good = set(cfg.gochar_good_houses[p])
        bias = 2 * len(good) / 12 - 1  # centre: a random sky scores 0
        per_area: dict[str, float] = defaultdict(float)
        for i in range(n):
            h = sign_distance(ref_sign, s.table.sign(Planet(p), i))
            sgn = (1.0 if h in good else -1.0) - bias
            for a in LIFE_AREAS:
                per_area[a] += sgn * cfg.relevance(a, h, p)
        for a, v in per_area.items():
            acc.add(a, f"{prefix}.{p}", weight * w * v / n / total)


def _bindus(acc: _Acc, cfg: ScoringConfig, s: _Sky, chart: Chart, weight: float, kind: str) -> None:
    if not weight:
        return
    bav = ashtakavarga(chart).bhinnashtakavarga
    pw = cfg.transit_planet_weight[kind]
    total = sum(pw[p] for p in SEVEN) or 1.0
    n = len(s.table.dates)
    lagna = chart.lagna.sign
    for p in SEVEN:
        w = pw[p]
        if not w:
            continue
        row = bav[Planet(p)]
        per_area: dict[str, float] = defaultdict(float)
        for i in range(n):
            sign = s.table.sign(Planet(p), i)
            q = (row[sign - 1] - 4) / 4
            h = sign_distance(lagna, sign)
            for a in LIFE_AREAS:
                per_area[a] += q * cfg.relevance(a, h, p)
        for a, v in per_area.items():
            acc.add(a, f"bindus.{p}", weight * w * v / n / total)


def _lord_quality(
    cfg: ScoringConfig, chart: Chart, ctx: Context, lord: Planet
) -> tuple[float, set[int]]:
    """Quality -1..1 of a dasha lord and the houses it touches."""
    q = (planet_strength(ctx, lord) - 0.5) * 2
    ruled = {h.number for h in chart.houses if h.lord == lord}
    if ruled and ruled <= DUSTHANA:
        q += cfg.dasha_dusthana_lord
    if ruled & (KENDRA - {1}) and ruled & (TRIKONA - {1}):
        q += cfg.dasha_yogakaraka
    houses = ruled | {chart.planet(lord).house}
    return max(-1.0, min(1.0, q)), houses


def _dasha(
    acc: _Acc, cfg: ScoringConfig, period: Period, chart: Chart, weight: float
) -> list[tuple[int, str]]:
    if not weight:
        return []
    vim = vimshottari(chart)
    ctx = Context(chart)
    samples = period.dates()
    if len(samples) > 12:  # evenly spaced samples for long periods
        step = len(samples) / 12
        samples = [samples[int(k * step)] for k in range(12)]
    share: dict[tuple[int, Planet], float] = defaultdict(float)
    for d in samples:
        at = datetime.combine(d, time(12), tzinfo=IST)
        try:
            running = current_periods(vim, at, levels=3)
        except ValueError:
            continue
        for level, p in enumerate(running, start=1):
            share[(level, p.lord)] += 1 / len(samples)
    for (level, lord), frac in sorted(share.items(), key=lambda kv: (kv[0][0], kv[0][1].value)):
        q, houses = _lord_quality(cfg, chart, ctx, lord)
        w = weight * cfg.dasha_level_weight.get(level, 0.0) * frac
        for a in LIFE_AREAS:
            rel = sum(cfg.area_houses[a].get(h, 0.0) for h in houses) + cfg.base_relevance
            if a in cfg.karaka_areas.get(lord.value, []):
                rel += cfg.karaka_relevance
            acc.add(a, f"dasha.{level}.{lord.value}", w * q * rel)
    mid = datetime.combine(period.start + timedelta(days=period.days // 2), time(12), tzinfo=IST)
    try:
        return [(i, p.lord.value) for i, p in enumerate(current_periods(vim, mid, 3), start=1)]
    except ValueError:
        return []


def _rules(acc: _Acc, period: Period, findings: ChartFindings, weight: float) -> None:
    if not weight:
        return
    t0, t1 = _utc(period.start), _utc(period.end + timedelta(days=1))
    for r in findings.active:
        if r.cancelled or r.family in ROUTINE_FAMILIES:
            continue
        if not any(w.start < t1 and w.end > t0 for w in r.activation):
            continue
        v = NATURE_SIGN[r.nature] * r.weight * r.strength
        for a in r.life_areas:
            acc.add(a, f"rule.{r.rule_id}", weight * v)


def _events(
    acc: _Acc,
    cfg: ScoringConfig,
    s: _Sky,
    period: Period,
    moon_sign: int,
    ayanamsa: Ayanamsa,
    weight: float,
    other_refs: tuple[int, ...],
) -> list[Event]:
    ev = cfg.events
    out: list[Event] = []
    mid = datetime.combine(period.start + timedelta(days=period.days // 2), time(12), tzinfo=IST)
    sat_sign = s.table.sign(Planet.SATURN, period.days // 2)
    phase, dhaiya = saturn_state(moon_sign, mid, sat_sign, ayanamsa)
    if phase:
        for a, v in ev.sade_sati.get(phase, {}).items():
            acc.add(a, f"event.sade_sati.{phase}", weight * v)
        out.append(Event("sade_sati", None, "saturn", None, str(phase)))
    if dhaiya is not None:
        kind = dhaiya
        for a, v in ev.dhaiya.get(kind, {}).items():
            acc.add(a, f"event.dhaiya.{kind}", weight * v)
        out.append(Event("dhaiya", None, "saturn", None, kind))
    n = len(s.table.dates)
    for p in RETRO_PLANETS:
        frac = sum(1 for x in s.table.speeds[Planet(p)] if x < 0) / n
        if frac:
            for a, v in ev.retrograde.get(p, {}).items():
                acc.add(a, f"event.retrograde.{p}", weight * v * frac)
    for st in s.stations:
        out.append(
            Event(
                "retrograde" if st.kind == "retrograde" else "direct",
                st.at.astimezone(IST).date(),
                st.planet.value,
            )
        )
    for e in s.eclipses:
        sign = sign_of(e.moon_longitude)
        factor = ev.eclipse_own_sign_factor if sign in (moon_sign, *other_refs) else 1.0
        for a, v in ev.eclipse.items():
            acc.add(a, f"event.eclipse.{e.kind}", weight * v * factor)
        out.append(Event("eclipse", e.maximum.astimezone(IST).date(), None, sign, e.kind))
    moon = s.table.longitudes[Planet.MOON]
    ch = sum(1 for lon in moon if sign_distance(moon_sign, sign_of(lon)) == 8) / n
    if ch:
        for a, v in ev.chandrashtama.items():
            acc.add(a, "event.chandrashtama", weight * v * ch)
    keep = set(cfg.key_dates.ingress_planets_by_period.get(period.kind, []))
    out += [
        Event("ingress", i.at.astimezone(IST).date(), i.planet.value, i.sign)
        for i in s.ingresses
        if i.planet.value in keep
    ]
    return out


def _varshphal(
    acc: _Acc, cfg: ScoringConfig, s: _Sky, chart: Chart, on: date, weight: float, kind: str
) -> VarshInfo:
    sr, nxt, years = varsha_containing(chart, on)
    annual = annual_chart(chart, sr)
    m = muntha_sign(chart, years)
    house = sign_distance(annual.lagna.sign, m)
    vw = cfg.varshphal
    q = (
        vw.muntha_effect
        if house in vw.muntha_good_houses
        else (-vw.muntha_effect if house in vw.muntha_bad_houses else 0.0)
    )
    if q and weight:
        for a in LIFE_AREAS:
            acc.add(a, "varshphal.muntha", weight * q * cfg.relevance(a, house))
    _gochar(acc, cfg, s, annual.lagna.sign, "varshphal.gochar", weight, kind)
    return VarshInfo(sr, nxt, years, annual.lagna.sign, m, house)


# ---------------------------------------------------------------- key dates


def _tithi(sun: float, moon: float) -> int:
    return int(((moon - sun) % 360.0) // 12.0) + 1


def _key_days(
    cfg: ScoringConfig, s: _Sky, moon_sign: int, janma_nak: int | None
) -> tuple[list[KeyDay], date]:
    kd = cfg.key_dates
    good_moon = set(cfg.gochar_good_houses["moon"])
    n = len(s.table.dates)
    per_day: list[tuple[dict[str, float], tuple[Msg, ...]]] = []
    for i in range(n):
        sun, moon = s.table.longitudes[Planet.SUN][i], s.table.longitudes[Planet.MOON][i]
        h = sign_distance(moon_sign, sign_of(moon))
        ms = -1.5 if h == 8 else (1.0 if h in good_moon else -0.5)
        tithi = _tithi(sun, moon)
        ts = 1.0 if tithi in kd.tithi_good else (-1.0 if tithi in kd.tithi_bad else 0.0)
        nak = nakshatra_pada(moon)[0]
        reasons = [
            Msg(key="horoscope.reason.moon_house", args={"house": h, "sign": sign_of(moon)}),
            Msg(key="horoscope.reason.tithi", args={"key": f"tithi.{_TITHI_KEYS[tithi - 1]}"}),
        ]
        tara_s = 0.0
        if janma_nak is not None:
            tara = (nak - janma_nak) % 27 % 9 + 1
            tara_s = -1.0 if tara in kd.tara_bad else 0.5
            reasons.append(Msg(key=f"horoscope.reason.tara.{tara}"))
        if h == 8:
            reasons.append(Msg(key="horoscope.reason.chandrashtama"))
        scores = {
            a: kd.moon_house_weight * ms * cfg.relevance(a, h, "moon")
            + kd.tithi_weight * ts
            + kd.tara_weight * tara_s
            for a in LIFE_AREAS
        }
        per_day.append((scores, tuple(reasons)))
    out: list[KeyDay] = []
    for a in LIFE_AREAS:
        vals = [d[0][a] for d in per_day]
        best = max(range(n), key=lambda i: (vals[i], -i))
        worst = min(range(n), key=lambda i: (vals[i], i))
        out.append(KeyDay(s.table.dates[best], a, "best", per_day[best][1]))
        if worst != best:
            out.append(KeyDay(s.table.dates[worst], a, "challenging", per_day[worst][1]))
    overall = [sum(d[0].values()) for d in per_day]
    best_day = s.table.dates[max(range(n), key=lambda i: (overall[i], -i))]
    return out, best_day


# ---------------------------------------------------------------- main


def _squash(raw: float, scale: float) -> int:
    return round(50 + 50 * math.tanh(raw / scale))


def score_period(subject: Subject, period: Period, cfg: ScoringConfig | None = None) -> PeriodScore:
    """Score every life area for ``period``. Deterministic for the same
    subject, period, ephemeris and config."""
    cfg = cfg or load_config()
    fw = cfg.factor_weight[period.kind]
    s = sky(period.start, period.end, subject.ayanamsa, subject.node_type)
    acc = _Acc()
    chart = subject.chart
    _gochar(acc, cfg, s, subject.moon_sign, "gochar", fw["transit_moon"], period.kind)
    dasha: list[tuple[int, str]] = []
    varsh = None
    refs: tuple[int, ...] = ()
    if chart is not None:
        refs = (chart.lagna.sign,)
        _gochar(acc, cfg, s, chart.lagna.sign, "gochar_lagna", fw["transit_lagna"], period.kind)
        _bindus(acc, cfg, s, chart, fw["bindus"], period.kind)
        dasha = _dasha(acc, cfg, period, chart, fw["dasha"])
        if subject.findings is not None:
            _rules(acc, period, subject.findings, fw["rules"])
        if period.kind == "yearly":
            varsh = _varshphal(acc, cfg, s, chart, period.start, fw["varshphal"], period.kind)
    events = _events(acc, cfg, s, period, subject.moon_sign, subject.ayanamsa, fw["events"], refs)
    events.sort(key=lambda e: (e.on or period.start, e.kind, e.planet or ""))
    areas = {}
    for a in LIFE_AREAS:
        contrib = {k: round(v, 6) for k, v in sorted(acc.c[a].items()) if round(v, 6)}
        raw = sum(contrib.values())
        areas[a] = AreaResult(a, _squash(raw, cfg.scale), round(raw, 6), contrib)
    wsum = sum(cfg.overall_area_weight.values())
    overall = round(sum(areas[a].score * w for a, w in cfg.overall_area_weight.items()) / wsum)
    janma = chart.planet(Planet.MOON).nakshatra if chart is not None else None
    key_days, best_day = _key_days(cfg, s, subject.moon_sign, janma)
    if period.kind == "daily":
        key_days = []
    return PeriodScore(
        period=period,
        moon_sign=subject.moon_sign,
        areas=areas,
        overall=overall,
        events=events,
        key_days=key_days,
        best_day=best_day,
        best_day_signs={
            p.value: s.table.sign(p, (best_day - period.start).days) for p in s.table.longitudes
        },
        dasha=dasha,
        varshphal=varsh,
        scoring_version=cfg.version,
    )
