"""Turn engine/rule results into text in one language.

* :func:`localize_findings`: rule names, interpretations (templates), reasons,
  cancellations, timing, life-area summaries, doshas and remedies.
* :func:`localize_matching`: koota names and explanations, verdict, flags and
  Manglik wording.

The input objects are kept intact (keys, numbers, messages) and text fields
are added next to them, so stored predictions stay auditable.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from pydantic import Field

from content import i18n
from content.i18n import format_date, format_list, t
from content.messages import render_all
from content.templates import (
    TemplateStore,
    score_band,
    store,
    strength_level,
)
from engine.models import Chart, MatchingResult, Planet
from rules.models import (
    LIFE_AREAS,
    ActiveRule,
    ChartFindings,
    DoshaSummary,
    RemedyItem,
    _Strict,
)

# ---------------------------------------------------------------- models


class LocalizedRule(ActiveRule):
    """A matched rule with its text in the response language."""

    name: str
    family_name: str
    strength_level: str = Field(description="strong / moderate / weak")
    interpretation: str
    timing: str | None = Field(description="Next activating dasha period, if any")
    reason_texts: list[str]
    cancellation_texts: list[str]


class LocalizedDosha(DoshaSummary):
    name: str
    status_text: str
    cancellation_texts: list[str]


class LocalizedRemedy(RemedyItem):
    text: str
    kind_name: str
    for_text: str


class LifeAreaSummary(_Strict):
    area: str
    name: str
    score: int
    band: str
    text: str


class LocalizedFindings(ChartFindings):
    """ChartFindings plus text in ``language`` (templates ``template_version``)."""

    active: list[LocalizedRule]  # type: ignore[assignment]
    doshas: list[LocalizedDosha]  # type: ignore[assignment]
    remedies: list[LocalizedRemedy]  # type: ignore[assignment]
    life_areas: list[LifeAreaSummary]
    disclaimer: str
    remedies_disclaimer: str
    language: str
    template_version: str


# ---------------------------------------------------------------- rule facts

_LORDSHIP = re.compile(r"^lordship\.l(\d+)_h(\d+)$")
_PLACEMENT = re.compile(r"^placement\.([a-z]+)_h(\d+)$")
_LORDS = re.compile(r"\.lords_(\d+)_(\d+)$")


def template_key(rule_id: str, tpl: TemplateStore | None = None, lang: str = "en") -> str | None:
    """Template entry for a rule: its own id, else the closest group
    (``dhana_yoga.lords_2_11`` → ``dhana_yoga``), following ``alias``."""
    s = tpl or store()
    if (m := _LORDSHIP.match(rule_id)) and m.group(1) == m.group(2):
        rule_id = "lordship_own"  # lord in its own house
    parts = rule_id.split(".")
    for n in range(len(parts), 0, -1):
        key = ".".join(parts[:n])
        for code in i18n.Catalog.chain(lang):
            entry = s.pack(code, "rules").get(key)
            if isinstance(entry, dict):
                alias = entry.get("alias")
                return str(alias) if isinstance(alias, str) else key
    return None


def frame_group(rule: ActiveRule) -> str:
    if rule.family in ("lordship", "placement"):
        return rule.family
    return {"benefic": "yoga", "malefic": "challenge"}.get(rule.nature, "mixed")


def _house_of(chart: Chart, planet: str) -> int | None:
    try:
        return chart.planet(Planet(planet)).house
    except (ValueError, KeyError, StopIteration):
        return None


def rule_facts(rule: ActiveRule, chart: Chart, lang: str) -> dict[str, Any]:
    """Localised engine facts for a rule's templates (keys = RULE_VARS)."""
    first = rule.planets[0] if rule.planets else None
    house: int | None = None
    house2: int | None = None
    planet = first
    if m := _LORDSHIP.match(rule.rule_id):
        house, house2 = int(m.group(1)), int(m.group(2))
    elif m := _PLACEMENT.match(rule.rule_id):
        planet, house = m.group(1), int(m.group(2))
    elif m := _LORDS.search(rule.rule_id):
        house, house2 = int(m.group(1)), int(m.group(2))
    elif rule.rule_id.startswith("dosha.kaal_sarp"):
        house = _house_of(chart, "rahu")
    elif planet:
        house = _house_of(chart, planet)
    sign = None
    if planet:
        try:
            sign = i18n.sign(chart.planet(Planet(planet)).sign, lang)
        except (ValueError, StopIteration):
            sign = None

    def ordinal(h: int | None) -> str:
        return i18n.house(h, lang) if h else ""

    return {
        "name": t(rule.name_key, lang),
        "planet": i18n.planet(planet, lang) if planet else "",
        "planets": format_list([i18n.planet(p, lang) for p in rule.planets], lang, "and"),
        "planet_drive": t(f"planet_drive.{planet}", lang) if planet else "",
        "house": ordinal(house),
        "house_topic": t(f"house.topic.{house}", lang) if house else "",
        "house2": ordinal(house2),
        "house2_topic": t(f"house.topic.{house2}", lang) if house2 else "",
        "lord": t(f"house.lord.{house}", lang) if house else "",
        "lord2": t(f"house.lord.{house2}", lang) if house2 else "",
        "sign": sign or "",
        "areas": format_list([t(f"life_area_lower.{a}", lang) for a in rule.life_areas], lang),
    }


def interpretation(
    rule: ActiveRule,
    chart: Chart,
    lang: str,
    seed: tuple[object, ...],
    tpl: TemplateStore | None = None,
) -> str:
    """Strength-aware text for one rule (cancelled rules get their own wording)."""
    s = tpl or store()
    level = "cancelled" if rule.cancelled else strength_level(rule.strength)
    facts = rule_facts(rule, chart, lang)
    key = template_key(rule.rule_id, s, lang)
    ctx_seed = (*seed, rule.rule_id)
    frame_ctx = facts | {
        "meaning": "",
        "strength_word": t(f"strength.{strength_level(rule.strength)}", lang),
        "cancel_reasons": format_list(
            [_clause(x) for x in render_all(rule.cancellation_reasons, lang)], lang
        ),
    }
    if key:
        own = s.render(lang, "rules", key, level, frame_ctx, ctx_seed)
        if own:
            return own
        frame_ctx["meaning"] = s.render(lang, "rules", key, "meaning", facts, ctx_seed) or ""
    text = s.render(lang, "frames", frame_group(rule), level, frame_ctx, ctx_seed)
    return text or " ".join(x for x in (facts["name"], frame_ctx["meaning"]) if x)


def _clause(text: str) -> str:
    """A sentence used inside another sentence: no final full stop or danda."""
    return text.strip().rstrip(".।")


def _timing(rule: ActiveRule, lang: str, at: datetime | None) -> str | None:
    if not rule.activation:
        return None
    upcoming = [w for w in rule.activation if at is None or w.end > at]
    if not upcoming:
        return None
    w = upcoming[0]
    period = t(
        "interpretation.dasha_period",
        lang,
        lord="\u2013".join(i18n.planet(p, lang) for p in w.path),  # en dash between dasha lords
        level=t(f"dasha.{w.level}", lang),
    )
    return t(
        "interpretation.activation",
        lang,
        period=period,
        start=format_date(w.start, lang, "long"),
        end=format_date(w.end, lang, "long"),
    )


def localize_findings(
    findings: ChartFindings,
    chart: Chart,
    lang: str,
    *,
    seed: str,
    on: date,
    at: datetime | None = None,
    tpl: TemplateStore | None = None,
) -> LocalizedFindings:
    """Findings with text in ``lang``. Deterministic for the same input,
    ``seed`` (user id or Moon sign), ``on`` (date) and versions."""
    s = tpl or store()
    base = (seed, on.isoformat())
    active = [
        LocalizedRule(
            **r.model_dump(),
            name=t(r.name_key, lang),
            family_name=t(f"family.{r.family}", lang),
            strength_level="cancelled" if r.cancelled else strength_level(r.strength),
            interpretation=interpretation(r, chart, lang, base, s),
            timing=_timing(r, lang, at),
            reason_texts=render_all(r.reasons, lang),
            cancellation_texts=render_all(r.cancellation_reasons, lang),
        )
        for r in findings.active
    ]
    names = {r.rule_id: t(r.name_key, lang) for r in findings.active}
    doshas = [
        LocalizedDosha(
            **d.model_dump(),
            name=t(d.name_key, lang),
            status_text=t("common.cancelled" if d.cancelled else "common.present", lang)
            + (f" ({t(f'manglik_severity.{d.severity}', lang)})" if d.severity else ""),
            cancellation_texts=[t(k, lang) for k in d.cancellation_keys],
        )
        for d in findings.doshas
    ]
    remedies = []
    for rem in findings.remedies:
        if rem.linked_to.startswith("planet."):
            _, planet, affliction = rem.linked_to.split(".")
            for_text = t(
                "remedy_link.planet",
                lang,
                planet=i18n.planet(planet, lang),
                affliction=t(f"affliction.{affliction}", lang),
            )
        else:
            for_text = t("remedy_link.dosha", lang, name=names.get(rem.linked_to, rem.linked_to))
        remedies.append(
            LocalizedRemedy(
                **rem.model_dump(),
                text=t(rem.key, lang),
                kind_name=t(f"remedy_kind.{rem.kind}", lang),
                for_text=for_text,
            )
        )
    return LocalizedFindings(
        **findings.model_dump(exclude={"active", "doshas", "remedies"}),
        active=active,
        doshas=doshas,
        remedies=remedies,
        life_areas=life_area_summaries(findings.life_area_scores, lang, base, s),
        disclaimer=t(findings.disclaimer_key, lang),
        remedies_disclaimer=t("disclaimer.remedies", lang),
        language=lang,
        template_version=s.version,
    )


def life_area_summaries(
    scores: dict[str, int], lang: str, seed: tuple[object, ...], tpl: TemplateStore | None = None
) -> list[LifeAreaSummary]:
    """One summary per life area from its 0-100 score. Health always carries
    the non-diagnostic note."""
    s = tpl or store()
    out = []
    for area in LIFE_AREAS:
        score = scores.get(area, 50)
        band = score_band(score)
        ctx = {"area": t(f"life_area_lower.{area}", lang), "score": score}
        text = s.render(lang, "life_areas", area, band, ctx, (*seed, "area")) or ""
        if area == "health":
            text = f"{text} {t('disclaimer.health', lang)}".strip()
        out.append(
            LifeAreaSummary(
                area=area, name=t(f"life_area.{area}", lang), score=score, band=band, text=text
            )
        )
    return out


def period_intro(
    period: str, score: int, on: date, lang: str, seed: str, tpl: TemplateStore | None = None
) -> str:
    """Opening line of a horoscope for a period (Stage 6 uses this)."""
    s = tpl or store()
    ctx = {
        "period": t(f"period.{period}", lang),
        "score": score,
        "date": format_date(on, lang, "long"),
    }
    return s.render(lang, "periods", period, score_band(score), ctx, (seed, on.isoformat())) or ""


# ---------------------------------------------------------------- matching

_KOOTA_PARAM_KEYS = {
    "varna": "varna",
    "vashya": "vashya",
    "yoni": "yoni",
    "graha_maitri": "planet",
    "gana": "gana",
    "nadi": "nadi",
}


class LocalizedKoota(_Strict):
    koota: str
    name: str
    points: float
    max_points: float
    explanation: str
    cancellation_texts: list[str]


class LocalizedManglik(_Strict):
    status: str
    severity: str
    references: str
    cancellation_texts: list[str]


class MatchingText(_Strict):
    """Matching text in one language."""

    kootas: list[LocalizedKoota]
    verdict: str
    flags: list[str]
    bride_manglik: LocalizedManglik
    groom_manglik: LocalizedManglik
    manglik_both: str | None
    language: str


def _koota_params(koota: str, params: dict[str, str], lang: str) -> dict[str, str]:
    category = _KOOTA_PARAM_KEYS.get(koota)
    out: dict[str, str] = {}
    for k, v in params.items():
        if k == "distance":
            out[k] = v.replace("_", "/")
        elif category and k in ("bride", "groom"):
            out[k] = t(f"{category}.{v}", lang)
        else:
            out[k] = str(v)
    return out


def _manglik(m: Any, lang: str) -> LocalizedManglik:
    return LocalizedManglik(
        status=t(m.status_key, lang),
        severity=t(f"manglik_severity.{m.severity}", lang),
        references=format_list(
            [t(f"manglik_reference.{r}", lang) for r in m.from_references], lang
        ),
        cancellation_texts=[t(k, lang) for k in m.cancellation_keys],
    )


def localize_matching(result: MatchingResult, lang: str) -> MatchingText:
    return MatchingText(
        kootas=[
            LocalizedKoota(
                koota=k.koota,
                name=t(f"koota.{k.koota}", lang),
                points=k.points,
                max_points=k.max_points,
                explanation=t(
                    k.explanation_key, lang, **_koota_params(k.koota, dict(k.params), lang)
                ),
                cancellation_texts=[t(c, lang) for c in k.cancellation_keys],
            )
            for k in result.kootas
        ],
        verdict=t(result.verdict_key, lang),
        flags=[t(f, lang) for f in result.flags],
        bride_manglik=_manglik(result.bride_manglik, lang),
        groom_manglik=_manglik(result.groom_manglik, lang),
        manglik_both=t("manglik.both", lang) if result.manglik_cancelled_by_both else None,
        language=lang,
    )
