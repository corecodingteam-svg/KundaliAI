"""Question timing engine (Stage 7A, ADR 0009).

For a natal chart and a topic (rules/library/questions/<topic>.yaml):

1. **Significators**: occupants of the topic's houses, their lords, planets
   aspecting them, the nakshatra lords of the occupants and lords, the
   karakas, the lord/occupants of the primary house in the topic's
   divisional chart, and Rahu/Ketu acting for a significator sign lord;
   ranked by role weight x house relevance x strength.
2. **Month-by-month score** over the requested range (default 5 years,
   max 15), each month sampled on several days at 12:00 IST:

   * ``dasha``: Maha / Antar / Pratyantar lords that are significators
     (strongest weight); afflicting lords pull down;
   * ``double_transit``: Jupiter and Saturn both occupying or aspecting a
     relevant house or its lord's sign, from the Lagna and from the Moon;
   * ``bindus``: Ashtakavarga bindus of the sign Jupiter/Saturn transit
     while they influence a relevant house;
   * ``rules``: the topic's supporting / obstructing rules (and other rules
     of its life area) whose activation windows include the month;
   * ``prior``: a plausibility prior (typical age), small and never decisive
     on its own (a month needs non-prior evidence to seed a window).

   ``raw = sum(weight x factor)``; ``score = 50 + 50 tanh(raw / scale)``.
3. **Windows**: seed at the best eligible month, grow while neighbours stay
   close to it (max 6 months), keep a buffer, repeat; top 3 with a relative
   score and a confidence label (strong / moderate / weak indicators).
4. **Delaying factors** from the chart (afflicted lord, Saturn or a node on
   the primary house, weak karaka, obstructing doshas) and the dasha.

Weights live in the versioned ``timing_v1.yaml``. Pure and deterministic:
no clock, no I/O beyond the ephemeris. Timings come only from here; an LLM
never produces them.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, time, timedelta
from functools import lru_cache

from engine.chart import aspect_distances, sign_of
from engine.constants import SIGN_LORDS
from engine.dasha.vimshottari import (
    CYCLE_YEARS,
    SEQUENCE,
    current_periods,
    dasha_timeline,
    vimshottari,
)
from engine.ephemeris import session
from engine.geo import julian_day_ut
from engine.models import Ayanamsa, Chart, ChartSettings, Dignity, NodeType, Planet
from engine.strength.ashtakavarga import ashtakavarga
from engine.vargas import varga_chart
from horoscope.periods import IST
from horoscope.questions.config import KarakaMode, TimingConfig, Topic, load_timing, load_topics
from rules.context import Context
from rules.findings import NATURE_SIGN, planet_strength
from rules.models import ChartFindings

ROUTINE_FAMILIES = {"lordship", "placement"}
DUSTHANA = {6, 8, 12}
NODES = (Planet.RAHU, Planet.KETU)
_REF_YEAR, _REF_MONTHS = 2000, 720  # reference sky for transit baselines


# ---------------------------------------------------------------- results


@dataclass(frozen=True)
class Role:
    kind: str  # occupant | lord | aspect | star_lord | karaka | varga | node_agent
    house: int | None = None
    via: str | None = None  # star_lord / node_agent: the planet it acts for


@dataclass(frozen=True)
class Significator:
    planet: str
    score: float  # 0-1, strongest = 1
    raw: float
    strength: float
    roles: tuple[Role, ...]


@dataclass(frozen=True)
class Affliction:
    planet: str
    degree: float  # 0-1
    reasons: tuple[str, ...]  # occupies_primary | aspects_primary | conjunct_lord


@dataclass(frozen=True)
class Fact:
    """A reason or delaying factor: template key + raw (unlocalised) args."""

    key: str
    args: tuple[tuple[str, object], ...] = ()
    weight: float = 0.0

    def get(self, name: str) -> object:
        return dict(self.args).get(name)


@dataclass(frozen=True)
class Month:
    month: date  # first day of the month
    score: float  # 0-100
    raw: float
    evidence: float  # raw without the prior
    contributions: dict[str, float]  # weighted, per factor
    factors: dict[str, float]  # unweighted, per factor
    dasha: tuple[str, str, str]  # most frequent (maha, antar, pratyantar)
    double_transit: tuple[str, int] | None  # (ref, house) of the best double transit
    jupiter_sign: int
    saturn_sign: int


@dataclass(frozen=True)
class Window:
    rank: int
    start: date  # first day of the first month
    end: date  # last day of the last month
    months: tuple[int, ...]  # indices into TimingResult.months
    score: float
    confidence: str  # strong | moderate | weak
    contributions: dict[str, float]  # mean weighted contribution per factor
    reasons: tuple[Fact, ...]
    peak: int
    close_to_best: bool = False  # within the tie margin of the best window


@dataclass(frozen=True)
class DashaUse:
    maha: str
    antar: str
    start: datetime
    end: datetime
    maha_score: float
    antar_score: float


@dataclass
class TimingResult:
    topic: str
    as_of: date
    months: list[Month]
    windows: list[Window]
    significators: list[Significator]
    afflictions: list[Affliction]
    delays: list[Fact]
    likelihood: str  # strong | moderate | weak
    dasha_periods: list[DashaUse]
    double_transit_months: list[tuple[date, str, int]]
    karakas: list[str]
    timing_version: str
    topics_version: str
    extra: dict[str, object] = field(default_factory=dict)


# ---------------------------------------------------------------- helpers


def month_add(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    return date(d.year + y, m + 1, 1)


def month_last(d: date) -> date:
    return month_add(d, 1) - timedelta(days=1)


def first_month(as_of: date) -> date:
    """The search starts with the month after ``as_of``."""
    return month_add(as_of.replace(day=1), 1)


def _aspects(planet: Planet, from_sign: int, settings: ChartSettings) -> set[int]:
    """Signs a planet in ``from_sign`` occupies or aspects."""
    return {from_sign} | {(from_sign + d - 2) % 12 + 1 for d in aspect_distances(planet, settings)}


@lru_cache(maxsize=8192)
def _transit_signs(
    year: int, month: int, day: int, ayanamsa: Ayanamsa, node_type: NodeType
) -> tuple[int, int]:
    """(Jupiter sign, Saturn sign) at 12:00 IST on a day (cached; the sky is
    shared by every chart)."""
    at = datetime.combine(date(year, month, day), time(12), tzinfo=IST).astimezone(UTC)
    jd = julian_day_ut(at)
    with session(ayanamsa) as s:
        j = s.sidereal(jd, Planet.JUPITER, node_type).longitude
        sa = s.sidereal(jd, Planet.SATURN, node_type).longitude
    return sign_of(j), sign_of(sa)


def _rule_matches(rule_id: str, patterns: list[str]) -> bool:
    return any(rule_id == p or rule_id.startswith(p + ".") for p in patterns)


# ---------------------------------------------------------------- significators


def significators(  # noqa: PLR0912 (one branch per role)
    chart: Chart, ctx: Context, topic: Topic, karakas: list[str], cfg: TimingConfig
) -> list[Significator]:
    """Planets signifying the topic, strongest first (score 0-1)."""
    rw = cfg.significator_roles
    roles: dict[Planet, list[tuple[Role, float]]] = {Planet(p): [] for p in _GRAHAS}
    for h, rel in sorted(topic.houses.items(), key=lambda kv: (-kv[1], kv[0])):
        house = chart.houses[h - 1]
        for occ in house.occupants:
            if occ in roles:
                roles[occ].append((Role("occupant", h), rw.occupant * rel))
                nl = chart.planet(occ).nakshatra_lord
                roles[nl].append((Role("star_lord", h, occ.value), rw.star_lord * rel))
        roles[house.lord].append((Role("lord", h), rw.lord * rel))
        nl = chart.planet(house.lord).nakshatra_lord
        roles[nl].append((Role("star_lord", h, house.lord.value), rw.star_lord * rel))
        for p, rs in roles.items():
            if house.sign in chart.planet(p).aspected_signs:
                rs.append((Role("aspect", h), rw.aspect * rel))
    for k in karakas:
        roles[Planet(k)].append((Role("karaka"), rw.karaka))
    if topic.varga != 1:
        vc = varga_chart(chart, topic.varga)
        vsign = (vc.lagna.sign + topic.primary_house - 2) % 12 + 1
        roles[SIGN_LORDS[vsign]].append((Role("varga", topic.primary_house), rw.varga))
        for vp in vc.planets:
            if vp.planet in roles and vp.sign == vsign:
                roles[vp.planet].append((Role("varga", topic.primary_house), rw.varga))
    raw: dict[Planet, float] = {}
    for p, rs in roles.items():
        raw[p] = sum(w for _, w in rs)
    for node in NODES:  # Rahu/Ketu give the results of their sign lord
        lord = chart.planet(node).sign_lord
        if raw.get(lord, 0.0) > 0 and lord not in NODES:
            roles[node].append((Role("node_agent", None, lord.value), rw.node_agent))
            raw[node] += rw.node_agent * min(1.0, raw[lord])
    out = []
    for p, rs in roles.items():
        if not rs:
            continue
        s = planet_strength(ctx, p)
        out.append((p, raw[p] * (0.75 + 0.5 * s), s, rs))
    top = max((v for _, v, _, _ in out), default=1.0) or 1.0
    res = [
        Significator(
            planet=p.value,
            score=round(v / top, 4),
            raw=round(v, 4),
            strength=round(s, 4),
            roles=tuple(sorted({r for r, _ in rs}, key=_role_order)),
        )
        for p, v, s, rs in out
    ]
    res.sort(key=lambda x: (-x.score, _GRAHAS.index(x.planet)))
    return res


_GRAHAS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
_ROLE_RANK = {"occupant": 0, "lord": 1, "karaka": 2, "aspect": 3, "varga": 4, "star_lord": 5,
              "node_agent": 6}  # fmt: skip


def _role_order(r: Role) -> tuple[int, int, str]:
    return (_ROLE_RANK[r.kind], r.house or 0, r.via or "")


def afflictions(chart: Chart, topic: Topic, cfg: TimingConfig) -> list[Affliction]:
    """Natural malefics on the primary house or with its lord."""
    house = chart.houses[topic.primary_house - 1]
    lord = chart.planet(house.lord)
    out = []
    for m in cfg.malefics:
        p = Planet(m)
        if p == house.lord:
            continue
        pp = chart.planet(p)
        why = []
        if pp.sign == house.sign:
            why.append("occupies_primary")
        elif house.sign in pp.aspected_signs:
            why.append("aspects_primary")
        if pp.sign == lord.sign or house.lord in pp.aspected_planets:
            why.append("conjunct_lord" if pp.sign == lord.sign else "aspects_lord")
        if why:
            out.append(Affliction(m, min(1.0, 0.5 * len(why) + 0.25), tuple(why)))
    return out


# ---------------------------------------------------------------- delays


def _delays(  # noqa: PLR0912 (one branch per delay check)
    chart: Chart,
    ctx: Context,
    topic: Topic,
    karakas: list[str],
    findings: ChartFindings,
    cfg: TimingConfig,
) -> list[Fact]:
    out: list[Fact] = []
    h = topic.primary_house
    house = chart.houses[h - 1]
    lord = chart.planet(house.lord)
    checks = set(topic.delay_checks)
    if "lord_afflicted" in checks:
        how = None
        if lord.dignity == Dignity.DEBILITATED:
            how = "debilitated"
        elif lord.combust:
            how = "combust"
        elif lord.house in DUSTHANA:
            how = "dusthana"
        else:
            for m in cfg.malefics:
                mp = chart.planet(Planet(m))
                if mp.planet == lord.planet:
                    continue
                if mp.sign == lord.sign:
                    how = "malefic_conjunct"
                    break
                if lord.planet in mp.aspected_planets and m in ("saturn", "rahu"):
                    how = "malefic_aspect"
                    break
        if how:
            out.append(Fact("delay.lord_afflicted", (("house", h), ("planet", lord.planet.value),
                                                     ("how", how))))  # fmt: skip
    if "saturn_on_house" in checks and house.lord != Planet.SATURN:
        sat = chart.planet(Planet.SATURN)
        if sat.sign == house.sign or house.sign in sat.aspected_signs:
            out.append(Fact("delay.saturn_on_house", (("house", h),)))
    if "node_on_house" in checks:
        for node in NODES:
            if chart.planet(node).sign == house.sign:
                out.append(Fact("delay.node_on_house", (("house", h), ("planet", node.value))))
    if "karaka_weak" in checks:
        for k in karakas:
            kp = chart.planet(Planet(k))
            if kp.dignity == Dignity.DEBILITATED:
                out.append(Fact("delay.karaka_weak", (("planet", k), ("how", "debilitated"))))
            elif kp.combust:
                out.append(Fact("delay.karaka_weak", (("planet", k), ("how", "combust"))))
    if "obstructing_rule" in checks:
        seen = set()
        for r in findings.active:
            if r.cancelled or r.rule_id in seen:
                continue
            if r.family not in ROUTINE_FAMILIES and _rule_matches(
                r.rule_id, topic.obstructing_rules
            ):
                seen.add(r.rule_id)
                out.append(Fact("delay.obstructing_rule", (("rule", r.name_key),)))
    del ctx
    return out


# ---------------------------------------------------------------- scoring


class _Scorer:
    def __init__(
        self,
        chart: Chart,
        findings: ChartFindings,
        topic: Topic,
        cfg: TimingConfig,
        sigs: list[Significator],
        affl: list[Affliction],
    ) -> None:
        self.chart, self.findings, self.topic, self.cfg = chart, findings, topic, cfg
        self.sig = {s.planet: s.score for s in sigs}
        self.affl = {a.planet: a.degree for a in affl}
        self.vim = vimshottari(chart)
        self.bav = ashtakavarga(chart).bhinnashtakavarga
        self.sav = ashtakavarga(chart).sarvashtakavarga
        self.settings = chart.settings
        self.refs = {"lagna": chart.lagna.sign, "moon": chart.planet(Planet.MOON).sign}
        self.birth = chart.birth.local_date
        # Target signs per relevant house (counted from each reference):
        # the house sign and the sign its lord occupies.
        self.targets: dict[str, list[tuple[int, float, set[int]]]] = {}
        for ref, rs in self.refs.items():
            rows = []
            for h, rel in sorted(topic.houses.items()):
                hs = (rs + h - 2) % 12 + 1
                lord_sign = self.chart.planet(SIGN_LORDS[hs]).sign
                rows.append((h, rel, {hs, lord_sign}))
            self.targets[ref] = rows
        self.listed = [
            r for r in findings.active
            if not r.cancelled and (_rule_matches(r.rule_id, topic.supporting_rules)
                                    or _rule_matches(r.rule_id, topic.obstructing_rules))
        ]  # fmt: skip
        self.area = [
            r for r in findings.active
            if not r.cancelled and r.family not in ROUTINE_FAMILIES and r not in self.listed
            and topic.life_area in r.life_areas
        ]  # fmt: skip
        self._sky_cache: dict[
            tuple[int, int], tuple[float, float, tuple[float, str, int] | None]
        ] = {}
        self.base = self._baselines()

    def _lord_value(self, lord: str) -> float:
        return self.sig.get(lord, 0.0) - self.cfg.dasha.affliction * self.affl.get(lord, 0.0)

    def _baselines(self) -> dict[str, float]:
        """Expected factor values, so a chart's typical month scores ~50:
        the dasha factor's exact Vimshottari time average, and the transit
        factors averaged over a fixed 60-year reference sky (2000-2059)."""
        cfg = self.cfg
        share = {lord.name: lord.years / CYCLE_YEARS for lord in SEQUENCE.lords}
        e_dasha = sum(
            w * sum(share[p] * self._lord_value(p) for p in share)
            for w in cfg.dasha.level_weight.values()
        )
        p_sig = sum(share[p] for p in share if self.sig.get(p, 0) >= 0.5)
        e_dasha += cfg.dasha.connection_bonus * p_sig * p_sig
        dts, bs = [], []
        for i in range(_REF_MONTHS):
            y, m = divmod(i, 12)
            js, ss = _transit_signs(_REF_YEAR + y, m + 1, 15, self.settings.ayanamsa,
                                    self.settings.node_type)  # fmt: skip
            dt, b, _ = self._sky(js, ss)
            dts.append(dt)
            bs.append(b)
        return {"dasha": e_dasha, "double_transit": _mean(dts), "bindus": _mean(bs)}

    def _sky(self, js: int, ss: int) -> tuple[float, float, tuple[float, str, int] | None]:
        """(double-transit value, bindu value, best double transit) for a
        Jupiter and Saturn sign."""
        key = (js, ss)
        hit = self._sky_cache.get(key)
        if hit is not None:
            return hit
        cfg = self.cfg
        dtc = cfg.double_transit
        jup = _aspects(Planet.JUPITER, js, self.settings)
        sat = _aspects(Planet.SATURN, ss, self.settings)
        total = 0.0
        infl = {"jupiter": False, "saturn": False}
        best_dt: tuple[float, str, int] | None = None
        for ref, rows in self.targets.items():
            rw = dtc.ref_weight.get(ref, 0.0)
            best = 0.0
            for h, rel, signs in rows:
                j, s = bool(jup & signs), bool(sat & signs)
                infl["jupiter"] |= j
                infl["saturn"] |= s
                v = (
                    dtc.both
                    if j and s
                    else (dtc.jupiter_only if j else (dtc.saturn_only if s else 0.0))
                )
                if j and s and (best_dt is None or rw * rel > best_dt[0]):
                    best_dt = (rw * rel, ref, h)
                best = max(best, v * rel)
            total += rw * best
        bv = []
        for p, sign in (("jupiter", js), ("saturn", ss)):
            if p in cfg.bindus.planets and infl[p]:
                q = (self.bav[Planet(p)][sign - 1] - 4) / 4
                q += cfg.bindus.sav_weight * (self.sav[sign - 1] - 28) / 12
                bv.append(q)
        out = (min(1.0, total), sum(bv) / len(bv) if bv else 0.0, best_dt)
        self._sky_cache[key] = out
        return out

    def month(self, first: date) -> Month:
        cfg = self.cfg
        samples = [first.replace(day=min(d, month_last(first).day)) for d in cfg.sample_days]
        dasha_vals, dt_vals, bindu_vals = [], [], []
        lords: Counter[tuple[str, str, str]] = Counter()
        best_dt: tuple[float, str, int] | None = None
        js = ss = 0
        for d in samples:
            at = datetime.combine(d, time(12), tzinfo=IST)
            try:
                chain = current_periods(self.vim, at, levels=3)
            except ValueError:
                chain = ()
            if chain:
                names = tuple(p.lord.value for p in chain)
                lords[(names[0], names[1], names[2])] += 1
                v = sum(
                    cfg.dasha.level_weight.get(i, 0.0) * self._lord_value(n)
                    for i, n in enumerate(names, start=1)
                )
                if self.sig.get(names[0], 0) >= 0.5 and self.sig.get(names[1], 0) >= 0.5:
                    v += cfg.dasha.connection_bonus
                dasha_vals.append(v)
            js, ss = _transit_signs(d.year, d.month, d.day, self.settings.ayanamsa,
                                    self.settings.node_type)  # fmt: skip
            dt, b, bd = self._sky(js, ss)
            dt_vals.append(dt)
            bindu_vals.append(b)
            if bd is not None and (best_dt is None or bd[0] > best_dt[0]):
                best_dt = bd
        base = self.base
        f = {
            "dasha": _mean(dasha_vals) - base["dasha"],
            "double_transit": _mean(dt_vals) - base["double_transit"],
            "bindus": max(-1.0, min(1.0, _mean(bindu_vals) - base["bindus"])),
            "rules": self._rules(first),
            "prior": self._prior(first),
        }
        contrib = {k: round(cfg.factor_weight[k] * v, 6) for k, v in f.items()}
        raw = sum(contrib.values())
        evidence = raw - contrib["prior"]
        score = 50 + 50 * math.tanh(raw / cfg.scale)
        top = lords.most_common(1)[0][0] if lords else ("", "", "")
        return Month(
            month=first,
            score=round(score, 4),
            raw=round(raw, 6),
            evidence=round(evidence, 6),
            contributions=contrib,
            factors={k: round(v, 6) for k, v in f.items()},
            dasha=top,
            double_transit=(best_dt[1], best_dt[2]) if best_dt else None,
            jupiter_sign=js,
            saturn_sign=ss,
        )

    def _rules(self, first: date) -> float:
        t0 = datetime.combine(first, time(0), tzinfo=IST)
        t1 = datetime.combine(month_add(first, 1), time(0), tzinfo=IST)
        v = 0.0
        for group, w in ((self.listed, self.cfg.rules.listed_weight),
                         (self.area, self.cfg.rules.area_weight)):  # fmt: skip
            for r in group:
                if r.activation and not any(a.start < t1 and a.end > t0 for a in r.activation):
                    continue
                factor = 1.0 if r.activation else 0.5  # static rules: half weight, every month
                sign = -1.0 if _rule_matches(r.rule_id, self.topic.obstructing_rules) else (
                    1.0 if _rule_matches(r.rule_id, self.topic.supporting_rules)
                    else NATURE_SIGN[r.nature])  # fmt: skip
                v += w * factor * sign * r.weight * r.strength
        return math.tanh(v)

    def _prior(self, first: date) -> float:
        if self.topic.age_prior is None:
            return 0.0
        mid = first + timedelta(days=14)
        return self.topic.age_prior.value((mid - self.birth).days / 365.25)


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


# ---------------------------------------------------------------- windows


def _windows(months: list[Month], cfg: TimingConfig) -> list[tuple[int, int]]:
    """Seed-and-grow windows as (first index, last index), best first."""
    w = cfg.windows
    n = len(months)
    free = [True] * n
    eligible = [m.evidence >= w.min_evidence for m in months]
    if not any(eligible):
        eligible = [True] * n  # nothing stands out: still show the best (weak) periods
    out: list[tuple[int, int]] = []
    while len(out) < w.count:
        cands = [i for i in range(n) if free[i] and eligible[i]]
        if not cands:
            break
        seed = max(cands, key=lambda i: (months[i].score, -i))
        lo = hi = seed
        floor = months[seed].score - w.grow_delta
        while hi - lo + 1 < w.max_months:
            left = lo - 1 if lo > 0 and free[lo - 1] and months[lo - 1].score >= floor else None
            right = (
                hi + 1 if hi < n - 1 and free[hi + 1] and months[hi + 1].score >= floor else None
            )
            if left is None and right is None:
                break
            if right is not None and (left is None or months[right].score >= months[left].score):
                hi = right
            else:
                lo = left  # type: ignore[assignment]
        out.append((lo, hi))
        for i in range(max(0, lo - w.buffer_months), min(n, hi + w.buffer_months + 1)):
            free[i] = False
    return out


LABEL_ORDER = ("strong", "moderate", "weak")


def _capped(label: str, cap: str) -> str:
    """The lower of the label and the birth-time cap."""
    return LABEL_ORDER[max(LABEL_ORDER.index(label), LABEL_ORDER.index(cap))]


def _confidence(ms: list[Month], cfg: TimingConfig) -> str:
    c = cfg.confidence
    mean = _mean([m.score for m in ms])
    dasha = _mean([m.factors["dasha"] for m in ms])
    dt = max(m.factors["double_transit"] for m in ms)
    if (
        mean >= c.strong.min_score
        and dasha >= c.strong.min_dasha
        and dt >= c.strong.min_double_transit
    ):
        return "strong"
    if mean >= c.moderate.min_score:
        return "moderate"
    return "weak"


def _reasons(
    ms: list[Month], sigs: dict[str, Significator], scorer: _Scorer, chart: Chart
) -> tuple[Fact, ...]:
    out: list[Fact] = []
    lords = Counter(m.dasha for m in ms if m.dasha[0])
    if lords:
        maha, antar, prat = lords.most_common(1)[0][0]
        best = max((antar, maha), key=lambda p: sigs[p].score if p in sigs else -1)
        if best in sigs and sigs[best].score >= 0.3:
            role = sigs[best].roles[0]
            out.append(Fact("reason.dasha", (("maha", maha), ("antar", antar), ("planet", best),
                                             ("role", role.kind), ("house", role.house or 0),
                                             ("via", role.via or "")),
                            _mean([m.contributions["dasha"] for m in ms])))  # fmt: skip
        elif prat in sigs and sigs[prat].score >= 0.5:
            role = sigs[prat].roles[0]
            out.append(Fact("reason.pratyantar", (("planet", prat), ("role", role.kind),
                                                  ("house", role.house or 0), ("via", role.via or "")),
                            _mean([m.contributions["dasha"] for m in ms])))  # fmt: skip
    dts = [m for m in ms if m.double_transit is not None]
    if dts:
        ref, house = dts[0].double_transit  # type: ignore[misc]
        out.append(Fact("reason.double_transit", (("house", house), ("ref", ref)),
                        _mean([m.contributions["double_transit"] for m in ms])))  # fmt: skip
    elif any(m.factors["double_transit"] > 0 for m in ms):
        out.append(Fact("reason.jupiter_transit", (("sign", ms[0].jupiter_sign),),
                        _mean([m.contributions["double_transit"] for m in ms])))  # fmt: skip
    peak = max(ms, key=lambda m: m.score)
    bindus = scorer.bav[Planet.JUPITER][peak.jupiter_sign - 1]
    if peak.factors["bindus"] > 0.2 and bindus >= 5:
        out.append(Fact("reason.bindus_high", (("planet", "jupiter"), ("sign", peak.jupiter_sign),
                                               ("count", bindus)), peak.contributions["bindus"]))  # fmt: skip
    t0 = datetime.combine(ms[0].month, time(0), tzinfo=IST)
    t1 = datetime.combine(month_add(ms[-1].month, 1), time(0), tzinfo=IST)
    for r in scorer.listed:
        if _rule_matches(r.rule_id, scorer.topic.supporting_rules) and (
            not r.activation or any(a.start < t1 and a.end > t0 for a in r.activation)
        ):
            out.append(Fact("reason.rule", (("rule", r.name_key),), r.weight * r.strength * 0.4))
            break
    if _mean([m.factors["prior"] for m in ms]) > 0.5:
        out.append(Fact("reason.age", (), _mean([m.contributions["prior"] for m in ms])))
    out.sort(key=lambda f: -f.weight)
    del chart
    return tuple(out[:4])


# ---------------------------------------------------------------- main


def time_question(
    chart: Chart,
    findings: ChartFindings,
    topic_id: str,
    as_of: date,
    months: int,
    *,
    gender: str | None = None,
    karaka_mode: KarakaMode | None = None,
    cfg: TimingConfig | None = None,
) -> TimingResult:
    """Score ``months`` months after ``as_of`` for a topic. Deterministic for
    the same chart, findings, inputs and config."""
    cfg = cfg or load_timing()
    topics = load_topics()
    topic = topics.get(topic_id)
    months = max(1, min(months, cfg.range_months["max"]))
    karakas = topic.karakas_for(karaka_mode or cfg.karaka_mode, gender)
    ctx = Context(chart)
    sigs = significators(chart, ctx, topic, karakas, cfg)
    affl = afflictions(chart, topic, cfg)
    scorer = _Scorer(chart, findings, topic, cfg, sigs, affl)
    start = first_month(as_of)
    rows = [scorer.month(month_add(start, i)) for i in range(months)]
    by_planet = {s.planet: s for s in sigs}
    cap = cfg.confidence.time_cap.get(chart.birth.accuracy.value, "strong")
    windows = []
    for rank, (lo, hi) in enumerate(
        sorted(
            _windows(rows, cfg),
            key=lambda w: (-_mean([m.score for m in rows[w[0] : w[1] + 1]]), w[0]),
        ),
        start=1,
    ):
        ms = rows[lo : hi + 1]
        windows.append(
            Window(
                rank=rank,
                start=ms[0].month,
                end=month_last(ms[-1].month),
                months=tuple(range(lo, hi + 1)),
                score=round(_mean([m.score for m in ms]), 4),
                confidence=_capped(_confidence(ms, cfg), cap),
                contributions={
                    k: round(_mean([m.contributions[k] for m in ms]), 6) for k in cfg.factor_weight
                },
                reasons=_reasons(ms, by_planet, scorer, chart),
                peak=max(range(lo, hi + 1), key=lambda i: (rows[i].score, -i)),
            )
        )
    if windows and cfg.confidence.tie_margin > 0:
        best = windows[0].score
        windows = [
            replace(w, close_to_best=w.rank > 1 and best - w.score < cfg.confidence.tie_margin)
            for w in windows
        ]
    delays = _delays(chart, ctx, topic, karakas, findings, cfg)
    if windows and rows:
        first_year = rows[: min(12, len(rows))]
        if (
            windows[0].start >= month_add(start, 12)
            and _mean([m.factors["dasha"] for m in first_year]) < 0.2
        ):
            delays.append(Fact("delay.dasha_later", (("start", windows[0].start),)))
    t0 = datetime.combine(start, time(0), tzinfo=IST).astimezone(UTC)
    t1 = datetime.combine(month_add(start, months), time(0), tzinfo=IST).astimezone(UTC)
    uses = [
        DashaUse(
            maha=p.path[0],
            antar=p.path[1],
            start=p.start,
            end=p.end,
            maha_score=by_planet[p.path[0]].score if p.path[0] in by_planet else 0.0,
            antar_score=by_planet[p.path[1]].score if p.path[1] in by_planet else 0.0,
        )  # fmt: skip
        for p in dasha_timeline(chart, 2, t0, t1)
        if p.level == 2
    ]
    order = {"strong": 0, "moderate": 1, "weak": 2}
    likelihood = min((w.confidence for w in windows), key=order.__getitem__, default="weak")
    extra: dict[str, object] = {"time_cap": cap}
    return TimingResult(
        topic=topic_id,
        as_of=as_of,
        months=rows,
        windows=windows,
        significators=sigs,
        afflictions=affl,
        delays=delays,
        likelihood=likelihood,
        dasha_periods=uses,
        double_transit_months=[
            (m.month, m.double_transit[0], m.double_transit[1])
            for m in rows
            if m.double_transit is not None
        ],
        karakas=karakas,
        timing_version=cfg.version,
        topics_version=topics.version,
        extra=extra,
    )
