"""Birth profiles and chart request/response bodies."""

from __future__ import annotations

import datetime as dt
from enum import StrEnum
from typing import Literal
from uuid import UUID

from pydantic import Field

from api.schemas.common import ApiModel, Page
from content.localize import LocalizedFindings
from engine.models import (
    Ashtakavarga,
    BirthInput,
    BirthTimeAccuracy,
    Chart,
    ChartSettings,
    DashaPeriod,
    DashaSettings,
    DashaSystem,
    Panchang,
    PanchangSettings,
    TransitReport,
    VargaChart,
    VargaMethods,
)

OFFSET_PATTERN = r"^[+-](0\d|1[0-4]):[0-5]\d(:[0-5]\d)?$"


class Relation(StrEnum):
    """Who the profile is, relative to the account holder."""

    SELF = "self"
    SPOUSE = "spouse"
    CHILD = "child"
    PARENT = "parent"
    SIBLING = "sibling"
    FRIEND = "friend"
    OTHER = "other"


class Gender(StrEnum):
    """Optional; used only for wording and base-rate baselines."""

    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNDISCLOSED = "undisclosed"


class BirthPlace(ApiModel):
    """Place of birth (from /v1/places/search, or entered manually)."""

    geoname_id: int | None = Field(default=None, description="GeoNames id when picked from search")
    name: str = Field(min_length=1, max_length=200)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str = Field(description="IANA time zone", examples=["Asia/Kolkata"])
    region: str | None = Field(
        default=None,
        pattern=r"^[A-Z]{2}\.[0-9A-Z]{1,3}$",
        description='GeoNames region from place search (e.g. "IN.36"); selects the lunar month '
        "system. If omitted, the nearest indexed place decides.",
    )


class BirthDetails(ApiModel):
    """Birth date, time and place as the user knows them."""

    date: dt.date
    time: dt.time | None = Field(
        default=None, description="Local clock time; null when unknown (12:00 is then used)"
    )
    time_accuracy: BirthTimeAccuracy = BirthTimeAccuracy.EXACT
    place: BirthPlace
    utc_offset: str | None = Field(
        default=None,
        pattern=OFFSET_PATTERN,
        description="Overrides time-zone rules, e.g. +04:51 for pre-1955 Bombay Time",
        examples=["+05:30"],
    )

    def to_engine(self) -> BirthInput:
        """Convert to the engine's input model."""
        accuracy = self.time_accuracy if self.time is not None else BirthTimeAccuracy.UNKNOWN
        return BirthInput(
            local_date=self.date,
            local_time=self.time or dt.time(12, 0),
            tz_name=self.place.timezone,
            latitude=self.place.latitude,
            longitude=self.place.longitude,
            manual_utc_offset=parse_offset(self.utc_offset) if self.utc_offset else None,
            accuracy=accuracy,
        )


def parse_offset(text: str) -> dt.timedelta:
    """'+05:30' / '-04:00' / '+05:53:20' -> timedelta."""
    sign = -1 if text.startswith("-") else 1
    parts = [int(x) for x in text[1:].split(":")] + [0]
    return sign * dt.timedelta(hours=parts[0], minutes=parts[1], seconds=parts[2])


BirthTimeSource = Literal["birth_certificate", "hospital_record", "family_memory", "estimate"]


class ProfileIn(ApiModel):
    """Create or replace a birth profile (max 20 per user, one ``self``).
    Name and birth details are encrypted at rest."""

    name: str = Field(min_length=1, max_length=100)
    relation: Relation = Relation.SELF
    gender: Gender = Gender.UNDISCLOSED
    birth: BirthDetails
    birth_time_source: BirthTimeSource | None = Field(
        default=None,
        description="Where the birth time comes from. Documented times (certificate, hospital "
        "record) are the only ones used for learning and backtests.",
    )
    settings: ChartSettings = Field(default_factory=ChartSettings)


class Profile(ProfileIn):
    """A stored birth profile."""

    id: UUID
    created_at: dt.datetime
    updated_at: dt.datetime


class ProfilePage(Page):
    """A page of profiles."""

    items: list[Profile]


# ---------------------------------------------------------------- charts & dashas


class CurrentDasha(ApiModel):
    """Active periods at one instant, Maha first."""

    system: DashaSystem
    at: dt.datetime
    periods: list[DashaPeriod]


class DashaNode(ApiModel):
    """A dasha period with its sub-periods (tree for the console)."""

    name: str
    lord: str
    level: int
    start: dt.datetime
    end: dt.datetime
    children: list[DashaNode] = Field(default_factory=list)


class DashaBlock(ApiModel):
    """Dasha summary in a chart preview."""

    vimshottari_current: CurrentDasha
    yogini_current: CurrentDasha
    vimshottari_mahadashas: list[DashaPeriod]
    yogini_mahadashas: list[DashaPeriod] = Field(default_factory=list)
    vimshottari_tree: list[DashaNode] | None = Field(
        default=None, description="Maha > Antar > Pratyantar (only with include_dasha_tree)"
    )
    yogini_tree: list[DashaNode] | None = Field(
        default=None, description="Maha > Antar (only with include_dasha_tree)"
    )
    balance_at_birth_years: float = Field(description="Years of the first Mahadasha left at birth")


class ChartPreviewIn(ApiModel):
    """Birth details in; nothing is stored."""

    birth: BirthDetails
    settings: ChartSettings = Field(default_factory=ChartSettings)
    varga_methods: VargaMethods = Field(default_factory=VargaMethods)
    dasha_settings: DashaSettings = Field(default_factory=DashaSettings)
    panchang_settings: PanchangSettings = Field(
        default_factory=PanchangSettings,
        description="Sunrise definition and month system (ayanamsa follows `settings`)",
    )
    include_dasha_tree: bool = Field(
        default=False, description="Also return the full Vimshottari (3-level) and Yogini trees"
    )
    at: dt.datetime | None = Field(
        default=None,
        description="Instant for current dasha and transits (default: now, set by the server)",
    )


class ChartImagePreviewIn(ApiModel):
    """Birth details + drawing options for a chart image; nothing is stored."""

    birth: BirthDetails
    settings: ChartSettings = Field(default_factory=ChartSettings)
    varga_methods: VargaMethods = Field(default_factory=VargaMethods)
    division: int = Field(
        default=1, description="1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45 or 60"
    )
    style: Literal["north", "south"] = "north"
    theme: Literal["light", "dark"] = "light"
    degrees: bool = False
    format: Literal["svg", "png"] = "svg"
    scale: int = Field(default=1, ge=1, le=3, description="PNG scale (1x, 2x, 3x)")


class ChartPreview(ApiModel):
    """D1 chart, all 16 vargas and current dashas."""

    chart: Chart
    vargas: list[VargaChart]
    vargottama: list[str] = Field(description='"lagna" and/or planet keys that are vargottama')
    dasha: DashaBlock
    panchang_at_birth: Panchang | None = Field(
        description="Hindu day (sunrise to sunrise) containing the birth; null without a sunrise"
    )
    transits: TransitReport = Field(description="Gochar at `at`, incl. Sade Sati / Dhaiya")
    ashtakavarga: Ashtakavarga
    findings: LocalizedFindings = Field(
        description="Rule-engine findings with names, interpretations, reasons and remedies in "
        "the response language (library weights; admin overrides apply from Stage 8)"
    )
    disclaimer: str = Field(description="Guidance-only disclaimer for findings and remedies")


class DashaTimeline(Page):
    """Dasha periods overlapping a window, depth-first (parents before children)."""

    system: DashaSystem
    levels: int
    items: list[DashaPeriod]
