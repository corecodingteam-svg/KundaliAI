"""Build ChartFindings: matched rules with strengths, timings, life-area
scores, doshas and remedies.

Strength (0-1) of a matched rule = mean strength of the planets involved,
plus the rule's strength modifiers, clamped. Planet strength comes from
dignity, combustion and Navamsa support (see PLANET_DIGNITY_SCORE). Life-area
scores are a provisional weighted sum (ML tunes the weights later, Stage 7):
50 + 50·tanh(Σ sign(nature) · weight · strength / 3).
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import timedelta

from engine import __version__ as engine_version
from engine.dasha.vimshottari import sub_periods, vimshottari
from engine.models import Chart, DashaPeriod, Dignity, Planet
from rules.context import Context
from rules.dsl import CompiledRule, Library, _own_or_exalted, load_library
from rules.models import (
    LIFE_AREAS,
    ActivationWindow,
    ActiveRule,
    ChartFindings,
    DoshaSummary,
    Msg,
    RemedyItem,
    RuleSettings,
)

PLANET_DIGNITY_SCORE: dict[Dignity | None, float] = {
    Dignity.EXALTED: 1.0,
    Dignity.MOOLATRIKONA: 0.9,
    Dignity.OWN_SIGN: 0.85,
    Dignity.GREAT_FRIEND: 0.75,
    Dignity.FRIEND: 0.65,
    Dignity.NEUTRAL: 0.55,
    Dignity.ENEMY: 0.4,
    Dignity.GREAT_ENEMY: 0.3,
    Dignity.DEBILITATED: 0.15,
    None: 0.5,  # nodes / outer planets
}
COMBUST_FACTOR = 0.6
NAVAMSA_BONUS = 0.1
NATURE_SIGN = {"benefic": 1.0, "malefic": -1.0, "mixed": 0.25}
ACTIVATION_HORIZON_YEARS = 100


@dataclass(frozen=True)
class Override:
    """Admin override for one rule (from the current DB ruleset version)."""

    enabled: bool
    weight: float


def planet_strength(ctx: Context, planet: Planet) -> float:
    """0-1 strength of a planet from dignity, combustion and Navamsa support."""
    s = PLANET_DIGNITY_SCORE[ctx.dignity(planet)]
    if ctx.combust(planet):
        s *= COMBUST_FACTOR
    if planet not in (Planet.RAHU, Planet.KETU):
        d9 = ctx.varga(9).planet(planet).sign
        if d9 == ctx.sign[planet] or _own_or_exalted(planet, d9):
            s += NAVAMSA_BONUS
    return min(1.0, max(0.0, s))


class _Timeline:
    """Vimshottari Maha and Antar periods, computed once per chart."""

    def __init__(self, chart: Chart) -> None:
        dasha = vimshottari(chart)
        horizon = chart.moment.utc_datetime + timedelta(
            days=round(ACTIVATION_HORIZON_YEARS * 365.25)
        )
        self.mahas = [p for p in dasha.periods if p.start < horizon]
        self.antars: list[DashaPeriod] = [
            a for m in self.mahas for a in sub_periods(m) if a.start < horizon
        ]
        self.birth = chart.moment.utc_datetime

    def windows(self, planets: frozenset[Planet], level: str) -> list[ActivationWindow]:
        names = {p.value for p in planets}
        out = [
            ActivationWindow(
                level="maha", path=list(m.path), start=max(m.start, self.birth), end=m.end
            )
            for m in self.mahas
            if m.name in names and m.end > self.birth
        ]
        if level == "maha_antar":
            out += [
                ActivationWindow(
                    level="antar", path=list(a.path), start=max(a.start, self.birth), end=a.end
                )
                for a in self.antars
                if a.name in names and a.end > self.birth
            ]
        return sorted(out, key=lambda w: (w.start, w.level))


def _activation_planets(
    rule: CompiledRule, involved: frozenset[Planet], ctx: Context
) -> frozenset[Planet]:
    act = rule.spec.activation.planets
    if act == "involved":
        return involved
    return frozenset(ctx.resolve(t) for t in act)


def evaluate_rule(
    rule: CompiledRule, ctx: Context, timeline: _Timeline | None, weight: float
) -> ActiveRule | None:
    """Evaluate one rule; None if its condition does not hold."""
    m = rule.condition.evaluate(ctx)
    if not m.ok:
        return None
    cancels: list[str] = []
    cancel_reasons: list[Msg] = []
    for key, node in rule.cancellations:
        cm = node.evaluate(ctx)
        if cm.ok:
            cancels.append(key)
            cancel_reasons += list(cm.reasons) or [Msg(key=f"rule.cancel.{key}")]
    involved = m.planets
    reasons = list(m.reasons)
    strength = sum(planet_strength(ctx, p) for p in involved) / len(involved) if involved else 0.5
    for key, node, add in rule.modifiers:
        mm = node.evaluate(ctx)
        if mm.ok:
            strength += add
            detail: list[Msg] = list(mm.reasons) or [Msg(key=f"rule.modifier.{key}")]
            reasons.append(
                Msg(
                    key=f"reason.strength_{'reduced' if add < 0 else 'raised'}",
                    args={"amount": f"{abs(add):.2f}", "items": detail},
                )
            )
    factor = rule.spec.strength_factor
    if factor != 1.0:
        reasons.append(Msg(key="reason.reported_at", args={"factor": f"{factor:g}"}))
    strength = round(min(1.0, max(0.0, strength * factor)), 4)
    acts = _activation_planets(rule, involved, ctx)
    return ActiveRule(
        rule_id=rule.spec.id,
        family=rule.spec.family,
        name_key=rule.spec.name_key,
        nature=rule.spec.nature,
        life_areas=list(rule.spec.life_areas),
        strength=strength,
        weight=weight,
        planets=sorted(p.value for p in involved),
        reasons=reasons,
        cancelled=bool(cancels),
        cancellation_keys=[f"rule.cancel.{k}" for k in cancels],
        cancellation_reasons=cancel_reasons,
        activation=timeline.windows(acts, rule.spec.activation.level) if timeline and acts else [],
        source=rule.spec.source,
    )


def _scores(active: list[ActiveRule]) -> dict[str, int]:
    totals = dict.fromkeys(LIFE_AREAS, 0.0)
    for r in active:
        if r.cancelled:
            continue
        for area in r.life_areas:
            totals[area] += NATURE_SIGN[r.nature] * r.weight * r.strength
    return {a: round(50 + 50 * math.tanh(v / 3.0)) for a, v in totals.items()}


def _doshas_and_remedies(
    active: list[ActiveRule], library: Library, ctx: Context
) -> tuple[list[DoshaSummary], list[RemedyItem]]:
    by_id = library.by_id()
    doshas: list[DoshaSummary] = []
    remedies: list[RemedyItem] = []
    for r in active:
        if r.family != "dosha":
            continue
        keys = list(by_id[r.rule_id].spec.remedies)
        severity = None
        cancelled = r.cancelled
        cancel_keys = list(r.cancellation_keys)
        if r.rule_id == "dosha.manglik":
            m = ctx.manglik
            severity = m.severity if m.severity != "none" else None
            cancelled = m.cancelled
            cancel_keys = list(m.cancellation_keys)
        doshas.append(
            DoshaSummary(
                rule_id=r.rule_id,
                name_key=r.name_key,
                present=True,
                cancelled=cancelled,
                severity=severity,
                cancellation_keys=cancel_keys,
                remedy_keys=keys if not cancelled else [],
            )
        )
        if not cancelled:
            remedies += [
                RemedyItem(key=k, kind=library.remedies[k].kind, linked_to=r.rule_id) for k in keys
            ]
    # Afflicted planets: debilitated (without Neecha Bhanga) or combust.
    bhanga = {r.planets[0] for r in active if r.rule_id.startswith("yoga.neecha_bhanga.")}
    for p in (
        Planet.SUN,
        Planet.MOON,
        Planet.MARS,
        Planet.MERCURY,
        Planet.JUPITER,
        Planet.VENUS,
        Planet.SATURN,
    ):
        affliction = None
        if ctx.dignity(p) is Dignity.DEBILITATED and p.value not in bhanga:
            affliction = "debilitated"
        elif ctx.combust(p):
            affliction = "combust"
        if affliction:
            for rem in library.remedies.values():
                if rem.planet == p.value:
                    remedies.append(
                        RemedyItem(
                            key=rem.id, kind=rem.kind, linked_to=f"planet.{p.value}.{affliction}"
                        )
                    )
    return doshas, remedies


_DEFAULT_LIBRARY: Library | None = None


def default_library() -> Library:
    """The validated rules/library (loaded once)."""
    global _DEFAULT_LIBRARY  # noqa: PLW0603
    if _DEFAULT_LIBRARY is None:
        _DEFAULT_LIBRARY = load_library()
    return _DEFAULT_LIBRARY


def build_findings(
    chart: Chart,
    *,
    library: Library | None = None,
    settings: RuleSettings | None = None,
    overrides: Mapping[str, Override] | None = None,
    ruleset_version: str | None = None,
    with_activation: bool = True,
) -> ChartFindings:
    """Evaluate every enabled rule against a chart. Deterministic for the
    same chart, library, overrides and settings."""
    lib = library or default_library()
    ctx = Context(chart, settings or RuleSettings())
    timeline = _Timeline(chart) if with_activation else None
    overrides = overrides or {}
    active: list[ActiveRule] = []
    for rule in lib.rules:
        ov = overrides.get(rule.spec.id)
        if ov is not None and not ov.enabled:
            continue
        weight = ov.weight if ov is not None else rule.spec.base_weight
        hit = evaluate_rule(rule, ctx, timeline, weight)
        if hit is not None and hit.rule_id == "dosha.manglik" and hit.cancelled:
            # Show the specific Manglik cancellations from the engine (Stage 3 logic).
            hit = hit.model_copy(
                update={
                    "cancellation_keys": list(ctx.manglik.cancellation_keys),
                    "cancellation_reasons": [Msg(key=k) for k in ctx.manglik.cancellation_keys],
                }
            )
        if hit is not None:
            active.append(hit)
    doshas, remedies = _doshas_and_remedies(active, lib, ctx)
    return ChartFindings(
        engine_version=engine_version,
        ruleset_version=ruleset_version or lib.version,
        settings=ctx.settings,
        active=active,
        life_area_scores=_scores(active),
        doshas=doshas,
        remedies=remedies,
    )
