"""The birth-chart report in the response language: every dosha (present,
mild, cancelled or not present, with the reasons), yogas grouped and ranked
by strength with the notable ones first, every Sade Sati cycle with its
phases, Dhaiya, and a key-events timeline. Built on the localized findings
(content.localize) and the lifetime timing (engine.lifetime); layout in
``report_v1.yaml`` (ADR 0011). Deterministic for the same inputs.
"""

from __future__ import annotations

from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from content import i18n
from content.i18n import format_date, t
from content.localize import LocalizedFindings, LocalizedRule, localize_findings
from engine.lifetime import lifetime
from engine.matching import manglik
from engine.models import Chart, KeyEvent, Planet
from rules.models import ChartFindings

CONFIG = Path(__file__).with_name("report_v1.yaml")


class _Out(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ReportRule(_Out):
    """One matched rule inside a section."""

    rule_id: str
    name: str
    strength: float = Field(ge=0, le=1)
    strength_level: str = Field(description="strong / moderate / weak / cancelled")
    cancelled: bool
    notable: bool
    secondary: bool = Field(description="Shown, never notable (e.g. Mahapurusha from the Moon)")
    planets: list[str]
    reasons: list[str]
    cancellations: list[str]
    interpretation: str
    timing: str | None = Field(description="Next activating dasha period, if any")
    source: str


class DoshaSection(_Out):
    group: str
    name: str
    status: Literal["present", "mild", "cancelled", "absent"]
    status_text: str
    details: list[str] = Field(description="Facts specific to this dosha (e.g. Mars per reference)")
    rules: list[ReportRule]
    note: str | None = None
    remedies: list[str]


class YogaSection(_Out):
    group: str
    name: str
    present: int
    notable: int
    rules: list[ReportRule] = Field(description="Strongest first; cancelled last")


class SadeSatiPhaseOut(_Out):
    phase: int
    start: date
    end: date


class SadeSatiOut(_Out):
    number: int
    start: date
    end: date
    age_start: float
    age_end: float
    current: bool
    past: bool
    phases: list[SadeSatiPhaseOut]


class DhaiyaOut(_Out):
    kind: Literal["kantaka", "ashtama"]
    name: str
    start: date
    end: date
    age_start: float
    current: bool


class KeyEventOut(_Out):
    kind: str
    title: str
    text: str
    start: date
    end: date | None
    age: float
    intensity: Literal["major", "moderate", "minor"]
    past: bool


class ReportSummary(_Out):
    doshas_present: int
    doshas_mild: int
    doshas_cancelled: int
    yogas_present: int
    yogas_notable: int
    sade_sati_now: bool
    sade_sati_text: str
    next_event: str | None


class BirthReport(_Out):
    report_version: str
    language: str
    as_of: date
    summary: ReportSummary
    doshas: list[DoshaSection]
    yogas: list[YogaSection]
    sade_sati: list[SadeSatiOut]
    dhaiya: list[DhaiyaOut]
    key_events: list[KeyEventOut]
    disclaimer: str
    remedies_disclaimer: str


@lru_cache(maxsize=1)
def load_layout() -> dict[str, Any]:
    return dict(yaml.safe_load(CONFIG.read_text(encoding="utf-8")))


def _members(section: dict[str, Any], rules: list[LocalizedRule]) -> list[LocalizedRule]:
    ids = set(section.get("rules", []))
    prefix = section.get("prefix")
    return [r for r in rules if r.rule_id in ids or (prefix and r.rule_id.startswith(prefix))]


def _rule(r: LocalizedRule, notable_min: float, secondary: set[str]) -> ReportRule:
    sec = r.rule_id in secondary
    return ReportRule(
        rule_id=r.rule_id, name=r.name, strength=r.strength, strength_level=r.strength_level,
        cancelled=r.cancelled, notable=not r.cancelled and not sec and r.strength >= notable_min,
        secondary=sec, planets=r.planets, reasons=r.reason_texts,
        cancellations=r.cancellation_texts, interpretation=r.interpretation, timing=r.timing,
        source=" · ".join(x for x in (r.source.text, r.source.chapter) if x),
    )  # fmt: skip


def _manglik_details(chart: Chart, lang: str) -> tuple[list[str], bool]:
    """Mars's house from each reference; True when only the 2nd house (the
    South Indian addition) makes it Manglik."""
    m = manglik(chart)
    lines = []
    flagged_houses = set()
    for ref, house in m.mars_houses.items():
        flagged = ref in m.from_references
        if flagged:
            flagged_houses.add(house)
        key = "report.manglik.flagged" if flagged else "report.manglik.clear"
        lines.append(t(key, lang, ref=t(f"manglik_reference.{ref}", lang),
                       house=i18n.house(house, lang)))  # fmt: skip
    return lines, bool(flagged_houses) and flagged_houses <= {2}


def _dosha_sections(
    chart: Chart, lf: LocalizedFindings, layout: dict[str, Any], lang: str
) -> list[DoshaSection]:
    out = []
    remedy_text = {r.linked_to: [] for r in lf.remedies}  # type: dict[str, list[str]]
    for r in lf.remedies:
        remedy_text[r.linked_to].append(r.text)
    for sec in layout["doshas"]:
        group = sec["group"]
        members = _members(sec, lf.active)
        rules = [_rule(r, 2.0, set()) for r in members]
        details: list[str] = []
        live = [r for r in members if not r.cancelled]
        status = "present" if live else ("cancelled" if members else "absent")
        if group == "manglik":
            details, second_only = _manglik_details(chart, lang)
            if status == "present" and second_only:
                status = "mild"
                details.append(t("report.manglik.second_house", lang))
        elif group == "gandmool" and live:
            moon = chart.planet(Planet.MOON)
            details.append(t("report.gandmool.where", lang,
                             nakshatra=i18n.nakshatra(moon.nakshatra, lang), pada=moon.pada))  # fmt: skip
            junction = layout["gandanta_padas"].get(moon.nakshatra) == moon.pada
            if not junction:
                status = "mild"
            details.append(
                t("report.gandmool." + ("junction" if junction else "not_junction"), lang)
            )
        elif group == "kaal_sarp" and live:
            details.append(t("report.kaal_sarp.type", lang, name=live[0].name))
        remedies = [x for r in live for x in remedy_text.get(r.rule_id, [])]
        out.append(
            DoshaSection(
                group=group, name=t(f"report.dosha.{group}", lang), status=status,
                status_text=t(f"report.status.{status}", lang), details=details, rules=rules,
                note=t(sec["note"], lang) if sec.get("note") else None,
                remedies=list(dict.fromkeys(remedies)),
            )  # fmt: skip
        )
    return out


def _yoga_sections(lf: LocalizedFindings, layout: dict[str, Any], lang: str) -> list[YogaSection]:
    out = []
    for sec in layout["yogas"]:
        secondary = set(sec.get("secondary", []))
        rules = [_rule(r, layout["notable_min_strength"], secondary)
                 for r in _members(sec, lf.active)]  # fmt: skip
        rules.sort(key=lambda r: (r.cancelled, r.secondary, -r.strength, r.rule_id))
        out.append(
            YogaSection(
                group=sec["group"], name=t(f"report.yoga.{sec['group']}", lang),
                present=sum(not r.cancelled for r in rules), notable=sum(r.notable for r in rules),
                rules=rules,
            )  # fmt: skip
        )
    return out


def _local(d: datetime, chart: Chart) -> date:
    return (d + chart.moment.utc_offset).date()


def _event(e: KeyEvent, chart: Chart, lang: str, as_of: datetime) -> KeyEventOut:
    planets = i18n.planet(e.planets[0], lang) if e.planets else ""
    args: dict[str, Any] = {"planet": planets}
    if e.path:
        args["lords"] = "–".join(i18n.planet(p, lang) for p in e.path)
    if e.ref:
        args["ref"] = t(f"report.ref.{e.ref}", lang)
    if e.sign:
        args["sign"] = i18n.sign(e.sign, lang)
    if e.eclipse_type:
        args["eclipse"] = t(f"report.eclipse.{e.eclipse_type}", lang)
    return KeyEventOut(
        kind=e.kind, title=t(f"report.event.{e.kind}.title", lang, **args),
        text=t(f"report.event.{e.kind}.text", lang, **args), start=_local(e.start, chart),
        end=_local(e.end, chart) if e.end else None, age=e.age, intensity=e.intensity,
        past=e.start < as_of,
    )  # fmt: skip


def birth_report(
    chart: Chart,
    findings: ChartFindings,
    lang: str,
    *,
    seed: str,
    at: datetime,
    years: int = 100,
    window: int = 10,
) -> BirthReport:
    """The whole report as of ``at`` (an aware datetime)."""
    layout = load_layout()
    on = (at + chart.moment.utc_offset).date()
    lf = localize_findings(findings, chart, lang, seed=seed, on=on, at=at)
    doshas = _dosha_sections(chart, lf, layout, lang)
    yogas = _yoga_sections(lf, layout, lang)
    life = lifetime(chart, at, years, window)
    sade = [
        SadeSatiOut(
            number=c.number, start=_local(c.start, chart), end=_local(c.end, chart),
            age_start=c.age_start, age_end=c.age_end, current=c.number == life.current_sade_sati,
            past=c.end <= at,
            phases=[SadeSatiPhaseOut(phase=p.phase or 0, start=_local(p.start, chart),
                                     end=_local(p.end, chart)) for p in c.phases],
        )  # fmt: skip
        for c in life.sade_sati
    ]
    dhaiya = [
        DhaiyaOut(kind=d.kind, name=t(f"saturn_phase.{d.kind}", lang),
                  start=_local(d.start, chart), end=_local(d.end, chart), age_start=d.age_start,
                  current=d.start <= at < d.end)  # fmt: skip
        for d in life.dhaiya
    ]
    events = [_event(e, chart, lang, at) for e in life.events]
    now = next((s for s in sade if s.current), None)
    upcoming = next((s for s in sade if not s.past and not s.current), None)
    if now:
        ss_text = t("report.sade_sati.now", lang, end=format_date(now.end, lang, "long"))
    elif upcoming:
        ss_text = t("report.sade_sati.next", lang, start=format_date(upcoming.start, lang, "long"),
                    age=round(upcoming.age_start))  # fmt: skip
    else:
        ss_text = t("report.sade_sati.none", lang)
    nxt = next((e for e in events if not e.past and e.intensity != "minor"), None)
    summary = ReportSummary(
        doshas_present=sum(d.status == "present" for d in doshas),
        doshas_mild=sum(d.status == "mild" for d in doshas),
        doshas_cancelled=sum(d.status == "cancelled" for d in doshas),
        yogas_present=sum(y.present for y in yogas),
        yogas_notable=sum(y.notable for y in yogas),
        sade_sati_now=now is not None,
        sade_sati_text=ss_text,
        next_event=(f"{nxt.title} · {format_date(nxt.start, lang, 'long')}" if nxt else None),
    )
    return BirthReport(
        report_version=layout["version"], language=lang, as_of=on, summary=summary,
        doshas=doshas, yogas=yogas, sade_sati=sade, dhaiya=dhaiya, key_events=events,
        disclaimer=lf.disclaimer, remedies_disclaimer=lf.remedies_disclaimer,
    )  # fmt: skip
