"""Schema and loader for golden D1 reference charts (tests/golden/charts_d1.json).

A case is either an **independent reference** (hand-copied from Jagannatha
Hora / Drik Panchang / AstroSage via reference_template.csv and
scripts/import_reference_csv.py) or **self-generated** (computed by
scripts/generate_sample_golden.py from raw Swiss Ephemeris calls). Self-generated
cases only check our wrapper code, not astronomical correctness, and are always
labelled as such.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

GOLDEN_DIR = Path(__file__).resolve().parent
CHARTS_D1 = GOLDEN_DIR / "charts_d1.json"
SCHEMA_VERSION = 2
SUPPORTED_SCHEMA_VERSIONS = (1, 2)

BODIES = (
    "lagna",
    "sun",
    "moon",
    "mars",
    "mercury",
    "jupiter",
    "venus",
    "saturn",
    "rahu",
    "ketu",
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class GoldenInput(_Strict):
    """Birth data exactly as entered in the reference software."""

    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD local date")
    time: str = Field(pattern=r"^\d{2}:\d{2}(:\d{2})?$", description="HH:MM[:SS] local 24h time")
    tz: str = Field(description="IANA time zone")
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    utc_offset: str | None = Field(
        default=None, pattern=r"^[+-]\d{2}:\d{2}(:\d{2})?$", description="Overrides tzdata"
    )
    ayanamsa: Literal["lahiri", "raman", "kp", "true_chitra"] = "lahiri"
    node_type: Literal["mean", "true"] = "mean"


class ExpectedBody(_Strict):
    """Reference values for one body."""

    sign: int = Field(ge=1, le=12)
    longitude: float = Field(ge=0, lt=360, description="Absolute sidereal longitude, degrees")
    precision_arcsec: float = Field(
        gt=0, description="Resolution of the reference value (1 = whole seconds, 60 = minutes)"
    )
    nakshatra: int | None = Field(default=None, ge=1, le=27)
    pada: int | None = Field(default=None, ge=1, le=4)
    vargas: dict[int, int] = Field(
        default_factory=dict, description="Division (e.g. 9, 10) -> varga sign 1-12"
    )


class ExpectedDasha(_Strict):
    """A Vimshottari Maha or Antar start date from the reference."""

    level: Literal["maha", "antar"]
    maha: str = Field(description="Mahadasha lord key, e.g. jupiter")
    antar: str | None = Field(default=None, description="Antardasha lord key (antar rows only)")
    start: datetime = Field(description="Start instant, timezone-aware (stored as UTC)")
    precision_seconds: float = Field(
        gt=0, description="Resolution of the reference (60 = minutes, 86400 = date only)"
    )


class GoldenCase(_Strict):
    """One reference chart."""

    id: str
    name: str = ""
    place: str = ""
    source: str = Field(description="Software/site and version the values came from")
    self_generated: bool = False
    notes: str = ""
    input: GoldenInput
    expected: dict[str, ExpectedBody]
    dasha_year_days: float = Field(default=365.25, description="Year length the reference used")
    dashas: list[ExpectedDasha] = Field(default_factory=list)
    ashtakavarga: dict[str, list[int]] = Field(
        default_factory=dict,
        description="BAV per planet (sun..saturn) and 'sav': 12 bindus each, Aries first",
    )


class GoldenFile(_Strict):
    """Top-level file."""

    schema_version: int = SCHEMA_VERSION
    cases: list[GoldenCase]


def load_cases(path: Path = CHARTS_D1) -> list[GoldenCase]:
    """Load and validate golden cases (empty list if the file does not exist)."""
    if not path.exists():
        return []
    data = GoldenFile.model_validate_json(path.read_text(encoding="utf-8"))
    if data.schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        raise ValueError(f"{path}: unsupported schema_version {data.schema_version}")
    unknown = {b for c in data.cases for b in c.expected} - set(BODIES)
    if unknown:
        raise ValueError(f"{path}: unknown bodies {sorted(unknown)}")
    return data.cases


def save_cases(cases: list[GoldenCase], path: Path = CHARTS_D1) -> None:
    """Write cases sorted by id (stable diffs)."""
    data = GoldenFile(cases=sorted(cases, key=lambda c: c.id))
    path.write_text(data.model_dump_json(indent=2, exclude_none=True) + "\n", encoding="utf-8")


def write_json_schema(path: Path = GOLDEN_DIR / "charts_d1.schema.json") -> None:
    """Export the JSON Schema for editors / external validation."""
    path.write_text(json.dumps(GoldenFile.model_json_schema(), indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- Stage 3: panchang & matching

PANCHANG_JSON = GOLDEN_DIR / "panchang.json"
MATCHING_JSON = GOLDEN_DIR / "matching.json"


class ExpectedElement(_Strict):
    """A panchang element prevailing at sunrise and when it ends."""

    number: int | None = Field(default=None, description="Tithi/nakshatra/yoga number")
    key: str | None = Field(default=None, description="Karana key (karanas repeat by name)")
    end: datetime | None = None


class ExpectedPanchang(_Strict):
    """Reference panchang values; times are timezone-aware."""

    sunrise: datetime | None = None
    sunset: datetime | None = None
    tithi: ExpectedElement | None = None
    nakshatra: ExpectedElement | None = None
    yoga: ExpectedElement | None = None
    karana: ExpectedElement | None = None
    rahu_kaal_start: datetime | None = None
    rahu_kaal_end: datetime | None = None
    precision_seconds: float = Field(default=60.0, description="Resolution of the reference times")


class PanchangInput(_Strict):
    """Date and place as entered in the reference."""

    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    city: str = ""
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    tz: str
    ayanamsa: Literal["lahiri", "raman", "kp", "true_chitra"] = "lahiri"
    sunrise_definition: Literal["upper_limb", "disc_center", "hindu"] = "upper_limb"


class PanchangCase(_Strict):
    """One reference panchang."""

    id: str
    source: str
    self_generated: bool = False
    notes: str = ""
    input: PanchangInput
    expected: ExpectedPanchang


class ExpectedMatching(_Strict):
    """Reference Guna Milan scores."""

    total: float | None = None
    kootas: dict[str, float] = Field(default_factory=dict)
    bride_manglik: bool | None = None
    groom_manglik: bool | None = None


class MatchingCase(_Strict):
    """One reference match (bride and groom births)."""

    id: str
    source: str
    self_generated: bool = False
    notes: str = ""
    bride: GoldenInput
    groom: GoldenInput
    expected: ExpectedMatching


class PanchangFile(_Strict):
    """tests/golden/panchang.json."""

    schema_version: int = 1
    cases: list[PanchangCase]


class MatchingFile(_Strict):
    """tests/golden/matching.json."""

    schema_version: int = 1
    cases: list[MatchingCase]


def load_panchang_cases(path: Path = PANCHANG_JSON) -> list[PanchangCase]:
    """Golden panchang cases (empty if the file does not exist)."""
    if not path.exists():
        return []
    return PanchangFile.model_validate_json(path.read_text(encoding="utf-8")).cases


def save_panchang_cases(cases: list[PanchangCase], path: Path = PANCHANG_JSON) -> None:
    """Write panchang cases sorted by id."""
    data = PanchangFile(cases=sorted(cases, key=lambda c: c.id))
    path.write_text(data.model_dump_json(indent=2, exclude_none=True) + "\n", encoding="utf-8")


def load_matching_cases(path: Path = MATCHING_JSON) -> list[MatchingCase]:
    """Golden matching cases (empty if the file does not exist)."""
    if not path.exists():
        return []
    return MatchingFile.model_validate_json(path.read_text(encoding="utf-8")).cases


def save_matching_cases(cases: list[MatchingCase], path: Path = MATCHING_JSON) -> None:
    """Write matching cases sorted by id."""
    data = MatchingFile(cases=sorted(cases, key=lambda c: c.id))
    path.write_text(data.model_dump_json(indent=2, exclude_none=True) + "\n", encoding="utf-8")
