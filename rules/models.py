"""Models for rule files and findings (rules/ layer, above engine/)."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

LIFE_AREAS = (
    "career",
    "wealth",
    "love_marriage",
    "health",
    "family",
    "education",
    "travel",
    "spirituality",
)
LifeArea = Literal[
    "career", "wealth", "love_marriage", "health", "family", "education", "travel", "spirituality"
]
Family = Literal[
    "mahapurusha_yoga",
    "raja_yoga",
    "dhana_yoga",
    "viparita_raja_yoga",
    "lunar_yoga",
    "solar_yoga",
    "yoga",
    "dosha",
    "lordship",
    "placement",
]
YOGA_FAMILIES = frozenset(
    {
        "mahapurusha_yoga",
        "raja_yoga",
        "dhana_yoga",
        "viparita_raja_yoga",
        "lunar_yoga",
        "solar_yoga",
        "yoga",
    }
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Msg(_Strict):
    """A translatable message: an i18n key plus arguments (keys and numbers,
    never display text). Rendered per language by ``content.messages``.

    Argument names carry their type (see ``content.messages.render``):
    ``planet*`` planet key, ``sign*`` sign number, ``house*`` house number
    (ordinal), ``houses`` list of house numbers, ``lord*`` house number (its
    lord), ``ref*`` reference token (lagna / planet / lord_of_N), ``planets``
    list of planet keys, nested ``Msg`` values and lists of them.
    """

    key: str
    args: dict[str, MsgArg] = Field(default_factory=dict)


MsgArg = str | int | float | list[int] | list[str] | Msg | list[Msg]
Msg.model_rebuild()


class RuleSettings(_Strict):
    """Switches for alternative definitions (ADR 0005)."""

    kaal_sarp_partial: bool = Field(
        default=False, description="Also report partial Kaal Sarp (one planet outside the axis)"
    )
    guru_chandal_include_ketu: bool = Field(
        default=False, description="Jupiter with Ketu also forms Guru Chandal"
    )
    mahapurusha_from_moon: bool = Field(
        default=True,
        description="Also report Pancha Mahapurusha from the Moon (at 0.5 strength, labelled)",
    )
    moon_benefic: Literal["waxing", "ashtami"] = Field(
        default="waxing",
        description="Moon is benefic when waxing (BPHS) or from Shukla to Krishna Ashtami",
    )
    pitra_wide: bool = Field(
        default=False, description="Wider Pitra dosha definition (Saturn links to Sun/9th)"
    )


class Source(_Strict):
    """Classical citation. ``verified`` is set by the astrologer after checking."""

    text: str
    chapter: str
    verse: str | None = None
    verified: bool = False
    note: str = ""


class Activation(_Strict):
    """Which Vimshottari periods activate a rule."""

    planets: Literal["involved"] | list[str] = "involved"
    level: Literal["maha", "maha_antar"] = "maha_antar"


class Rule(_Strict):
    """A validated rule (condition trees are parsed separately by rules.dsl)."""

    id: str = Field(pattern=r"^[a-z][a-z0-9_]*(\.[a-z0-9_]+)+$")
    family: Family
    name_key: str
    condition: dict[str, Any]
    strength_modifiers: list[dict[str, Any]] = Field(default_factory=list)
    life_areas: list[LifeArea]
    nature: Literal["benefic", "malefic", "mixed"]
    activation: Activation = Field(default_factory=Activation)
    cancellations: list[dict[str, Any]] = Field(default_factory=list)
    remedies: list[str] = Field(default_factory=list)
    source: Source
    base_weight: float = Field(ge=0, le=1)
    strength_factor: float = Field(
        default=1.0, gt=0, le=1, description="Multiplier on strength (e.g. 0.5 for 'from Moon')"
    )
    version: str = Field(pattern=r"^\d+$")


class Remedy(_Strict):
    """A remedy suggestion (text via i18n key = id). Always shown with a disclaimer."""

    id: str = Field(pattern=r"^remedy\.[a-z0-9_.]+$")
    kind: Literal["gemstone", "mantra", "charity", "fasting"]
    planet: str | None = None


# ---------------------------------------------------------------- findings


class ActivationWindow(_Strict):
    """A Vimshottari period in which a rule is expected to give results."""

    level: Literal["maha", "antar"]
    path: list[str] = Field(description="Dasha lords from Maha down, e.g. ['jupiter', 'venus']")
    start: datetime
    end: datetime


class ActiveRule(_Strict):
    """One matched rule."""

    rule_id: str
    family: str
    name_key: str
    nature: str
    life_areas: list[str]
    strength: float = Field(ge=0, le=1)
    weight: float = Field(ge=0, le=1)
    planets: list[str]
    reasons: list[Msg] = Field(description="Why the rule matched (translatable messages)")
    cancelled: bool = False
    cancellation_keys: list[str] = Field(default_factory=list)
    cancellation_reasons: list[Msg] = Field(
        default_factory=list, description="Cancelling factors (shown, never hidden)"
    )
    activation: list[ActivationWindow] = Field(default_factory=list)
    source: Source


class DoshaSummary(_Strict):
    """A dosha found in the chart."""

    rule_id: str
    name_key: str
    present: bool
    cancelled: bool
    severity: Literal["mild", "strong"] | None = None
    cancellation_keys: list[str]
    remedy_keys: list[str]


class RemedyItem(_Strict):
    """A remedy linked to a dosha or an afflicted planet."""

    key: str
    kind: str
    linked_to: str = Field(description="Rule id or 'planet.<key>.<affliction>'")
    requires_disclaimer: bool = True


class ChartFindings(_Strict):
    """Interpretation of one chart by the rule library."""

    engine_version: str
    ruleset_version: str
    settings: RuleSettings
    active: list[ActiveRule]
    life_area_scores: dict[str, int] = Field(description="0-100 per life area (50 = neutral)")
    doshas: list[DoshaSummary]
    remedies: list[RemedyItem]
    disclaimer_key: str = "disclaimer.guidance"

    def yogas(self, include_cancelled: bool = True) -> list[ActiveRule]:
        """Yogas found; cancelled ones are included (flagged) unless asked otherwise."""
        return [
            r
            for r in self.active
            if r.family in YOGA_FAMILIES and (include_cancelled or not r.cancelled)
        ]
