"""Pydantic models for every engine input and output.

All models are frozen (immutable) so results can be cached and compared.
Angles are in decimal degrees; sidereal longitudes are in [0, 360).
"""

from datetime import date, datetime, time, timedelta
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


# ---------------------------------------------------------------- enums


class BirthTimeAccuracy(StrEnum):
    """How precisely the birth time is known."""

    EXACT = "exact"
    APPROX_15MIN = "approx_15min"
    APPROX_1HR = "approx_1hr"
    UNKNOWN = "unknown"


class Ayanamsa(StrEnum):
    """Supported sidereal ayanamsas (Swiss Ephemeris modes in engine/ephemeris.py)."""

    LAHIRI = "lahiri"
    RAMAN = "raman"
    KP = "kp"
    TRUE_CHITRA = "true_chitra"


class HouseSystem(StrEnum):
    """Supported house systems."""

    WHOLE_SIGN = "whole_sign"
    EQUAL = "equal"
    SRIPATI = "sripati"


class NodeType(StrEnum):
    """Lunar node calculation."""

    MEAN = "mean"
    TRUE = "true"


class Planet(StrEnum):
    """Bodies used by the engine."""

    SUN = "sun"
    MOON = "moon"
    MARS = "mars"
    MERCURY = "mercury"
    JUPITER = "jupiter"
    VENUS = "venus"
    SATURN = "saturn"
    RAHU = "rahu"
    KETU = "ketu"
    URANUS = "uranus"
    NEPTUNE = "neptune"
    PLUTO = "pluto"


class Relationship(StrEnum):
    """Five-fold (panchadha) planetary relationship."""

    GREAT_FRIEND = "great_friend"
    FRIEND = "friend"
    NEUTRAL = "neutral"
    ENEMY = "enemy"
    GREAT_ENEMY = "great_enemy"


class Dignity(StrEnum):
    """Dignity of a planet in its sign."""

    EXALTED = "exalted"
    MOOLATRIKONA = "moolatrikona"
    OWN_SIGN = "own_sign"
    GREAT_FRIEND = "great_friend"
    FRIEND = "friend"
    NEUTRAL = "neutral"
    ENEMY = "enemy"
    GREAT_ENEMY = "great_enemy"
    DEBILITATED = "debilitated"


# ---------------------------------------------------------------- place & time


class PlaceResult(_Frozen):
    """One place-search hit."""

    geoname_id: int
    name: str = Field(description="Display name in the requested language (English fallback)")
    matched_name: str = Field(description="The name or alias the query matched")
    admin1: str | None = Field(description="State / province in the requested language")
    country_code: str
    country: str
    region: str | None = Field(
        default=None, description='GeoNames "<country>.<admin1>" code, e.g. IN.36 (Uttar Pradesh)'
    )
    latitude: float
    longitude: float
    timezone: str = Field(description="IANA time zone (timezonefinder; GeoNames as fallback)")
    population: int


class BirthMoment(_Frozen):
    """A local birth date/time resolved to UTC and Julian Day."""

    local_datetime: datetime = Field(description="Naive local wall-clock time as entered")
    tz_name: str
    utc_datetime: datetime
    utc_offset: timedelta = Field(description="Offset actually applied (local = UTC + offset)")
    jd_ut: float = Field(description="Julian Day in Universal Time (UT1)")
    dst_ambiguous: bool = Field(description="Local time occurred twice (clocks set back)")
    dst_nonexistent: bool = Field(description="Local time was skipped (clocks set forward)")
    historical_offset_used: bool = Field(
        description="Offset differs from the zone's modern standard/DST offsets (e.g. 1942 India war time)"
    )
    manual_offset_used: bool
    india_local_time_warning: bool = Field(
        description="Indian birth before 1955: records may use Bombay/Calcutta local time or war time"
    )
    alternate_utc_datetime: datetime | None = Field(
        default=None, description="Other valid reading of an ambiguous or skipped local time"
    )


# ---------------------------------------------------------------- chart I/O


class BirthInput(_Frozen):
    """Everything needed to cast a chart. Contains no names (privacy)."""

    local_date: date
    local_time: time
    tz_name: str = Field(description="IANA time zone, e.g. Asia/Kolkata")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    manual_utc_offset: timedelta | None = Field(
        default=None, description="Overrides tzdata, e.g. +04:51 for pre-1955 Bombay Time"
    )
    accuracy: BirthTimeAccuracy = BirthTimeAccuracy.EXACT


class ChartSettings(_Frozen):
    """Calculation options. Defaults follow ADR 0001."""

    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI
    house_system: HouseSystem = HouseSystem.WHOLE_SIGN
    node_type: NodeType = NodeType.MEAN
    include_outer_planets: bool = False
    node_aspects: tuple[int, ...] = Field(
        default=(5, 7, 9), description="Sign aspects of Rahu/Ketu, counted inclusively"
    )
    node_exaltation: Literal["none", "taurus", "gemini"] = Field(
        default="taurus",
        description="Rahu exalted in Taurus (Ketu Scorpio) or Gemini (Ketu Sagittarius)",
    )


class BodyPosition(_Frozen):
    """Raw sidereal ephemeris output for one body."""

    planet: Planet
    longitude: float
    latitude: float
    speed: float = Field(description="Longitude speed, degrees/day")
    retrograde: bool


class Placement(_Frozen):
    """Zodiacal placement shared by planets and the Lagna."""

    longitude: float
    sign: int = Field(ge=1, le=12)
    degree_in_sign: float
    nakshatra: int = Field(ge=1, le=27)
    pada: int = Field(ge=1, le=4)
    nakshatra_lord: Planet
    sign_lord: Planet
    house: int = Field(ge=1, le=12)


class PlanetPlacement(Placement):
    """A planet in the D1 chart."""

    planet: Planet
    latitude: float
    speed: float
    retrograde: bool
    dignity: Dignity | None = Field(description="None for outer planets (and nodes when disabled)")
    combust: bool
    distance_from_sun: float | None
    aspected_signs: tuple[int, ...]
    aspected_planets: tuple[Planet, ...]


class House(_Frozen):
    """A bhava. ``start`` is the sandhi (beginning) and ``madhya`` the middle."""

    number: int = Field(ge=1, le=12)
    sign: int = Field(ge=1, le=12, description="Sign of the house madhya")
    lord: Planet
    start: float
    madhya: float
    occupants: tuple[Planet, ...]


class Conjunction(_Frozen):
    """Two or more grahas in the same sign."""

    sign: int
    planets: tuple[Planet, ...]


class PlanetaryWar(_Frozen):
    """Graha yuddha between two of Mars, Mercury, Jupiter, Venus, Saturn."""

    planets: tuple[Planet, Planet]
    separation: float
    winner: Planet


class Friendship(_Frozen):
    """How ``planet`` regards ``other`` (relationships are not symmetric)."""

    planet: Planet
    other: Planet
    natural: Relationship
    temporal: Relationship
    compound: Relationship


class Chart(_Frozen):
    """A complete D1 (Rashi) chart."""

    engine_version: str
    settings: ChartSettings
    birth: BirthInput
    moment: BirthMoment
    ayanamsa_degrees: float
    lagna: Placement
    planets: tuple[PlanetPlacement, ...]
    houses: tuple[House, ...]
    conjunctions: tuple[Conjunction, ...]
    planetary_wars: tuple[PlanetaryWar, ...]
    friendships: tuple[Friendship, ...]

    def planet(self, p: Planet) -> PlanetPlacement:
        """Look up one planet's placement."""
        for pp in self.planets:
            if pp.planet == p:
                return pp
        raise KeyError(p)


# ---------------------------------------------------------------- divisional charts


class VargaMethods(_Frozen):
    """Calculation method for vargas where traditions differ (see ADR 0003)."""

    d2: Literal["parashari", "parivritti"] = "parashari"
    d3: Literal["parashari", "parivritti"] = "parashari"
    d30: Literal["parashari", "parivritti"] = "parashari"


class VargaPlacement(_Frozen):
    """Sign and whole-sign house (from the varga Lagna) of a body in a varga."""

    sign: int = Field(ge=1, le=12)
    house: int = Field(ge=1, le=12)
    sign_lord: Planet


class VargaPlanet(VargaPlacement):
    """A planet in a varga."""

    planet: Planet
    vargottama: bool | None = Field(
        default=None, description="Same sign in D1 and D9 (set on the D9 chart only)"
    )


class VargaChart(_Frozen):
    """A divisional chart (D1-D60)."""

    division: int
    method: str = Field(description="Calculation method used, e.g. parashari")
    lagna: VargaPlacement
    lagna_vargottama: bool | None = None
    planets: tuple[VargaPlanet, ...]

    def planet(self, p: Planet) -> VargaPlanet:
        """Look up one planet's varga placement."""
        for vp in self.planets:
            if vp.planet == p:
                return vp
        raise KeyError(p)


# ---------------------------------------------------------------- dashas


class DashaSystem(StrEnum):
    """Supported dasha systems."""

    VIMSHOTTARI = "vimshottari"
    YOGINI = "yogini"
    CHARA = "chara"


class DashaSettings(_Frozen):
    """Dasha options."""

    year_days: float = Field(
        default=365.25, gt=300, lt=400, description="Days per dasha year (365.25 default)"
    )


class DashaPeriod(_Frozen):
    """One dasha period at any level (1 = Maha, 2 = Antar, ... 5 = Prana)."""

    system: DashaSystem
    level: int = Field(ge=1, le=5)
    lord: Planet = Field(description="Ruling planet (for Yogini: the yogini's planet)")
    name: str = Field(description="Planet key, or yogini key for Yogini dasha")
    path: tuple[str, ...] = Field(description="Names from Maha down to this period")
    start: datetime = Field(description="UTC, inclusive")
    end: datetime = Field(description="UTC, exclusive")


class Dasha(_Frozen):
    """Mahadasha sequence from birth, with the birth balance."""

    system: DashaSystem
    settings: DashaSettings
    birth_utc: datetime
    moon_longitude: float
    birth_nakshatra: int = Field(ge=1, le=27)
    elapsed_fraction: float = Field(
        ge=0, lt=1, description="Fraction of first period elapsed at birth"
    )
    balance_years: float = Field(description="Years of the first Mahadasha remaining at birth")
    periods: tuple[DashaPeriod, ...] = Field(description="Level-1 periods covering birth onwards")


# ---------------------------------------------------------------- panchang


class PanchangSettings(_Frozen):
    """Panchang options (ADR 0004)."""

    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI
    sunrise: Literal["upper_limb", "disc_center", "hindu"] = Field(
        default="upper_limb",
        description="upper_limb: upper edge + refraction (almanac); disc_center: centre + "
        "refraction; hindu: centre, no refraction",
    )
    month_system: Literal["auto", "amanta", "purnimanta"] = Field(
        default="auto",
        description="auto: by region (Purnimanta in North Indian states, else Amanta); "
        "amanta/purnimanta: user preference, overrides the region",
    )
    abhijit_wednesday_exception: bool = Field(
        default=True, description="Mark Abhijit muhurat as not auspicious on Wednesdays (Drik)"
    )


class PanchangSpan(_Frozen):
    """One tithi / nakshatra / yoga / karana and when it runs (local time)."""

    number: int = Field(description="Tithi 1-30, nakshatra 1-27, yoga 1-27, karana 1-60")
    key: str = Field(description="i18n key, e.g. tithi.shukla_panchami, karana.vishti")
    start: datetime
    end: datetime


class TimeWindow(_Frozen):
    """A local time interval."""

    start: datetime
    end: datetime


class LunarMonth(_Frozen):
    """Hindu lunar month (masa)."""

    system: Literal["amanta", "purnimanta"]
    number: int = Field(ge=1, le=12, description="1 = Chaitra ... 12 = Phalguna")
    key: str = Field(description="i18n key, e.g. masa.kartika")
    adhika: bool = Field(description="Intercalary (leap) month")


class Panchang(_Frozen):
    """Panchang for one civil date at one place (Hindu day = sunrise to sunrise).

    Element tuples cover sunrise to next sunrise; the first entry is the one
    prevailing at sunrise.
    """

    date: date
    latitude: float
    longitude: float
    tz_name: str
    settings: PanchangSettings
    sunrise: datetime
    sunset: datetime
    next_sunrise: datetime
    moonrise: datetime | None
    moonset: datetime | None
    vara: int = Field(ge=1, le=7, description="1 = Sunday (Ravivara)")
    vara_lord: Planet
    paksha: Literal["shukla", "krishna"] = Field(description="At sunrise")
    tithis: tuple[PanchangSpan, ...]
    nakshatras: tuple[PanchangSpan, ...]
    yogas: tuple[PanchangSpan, ...]
    karanas: tuple[PanchangSpan, ...]
    region: str | None = Field(description='GeoNames region used, e.g. "IN.36" (Uttar Pradesh)')
    month: LunarMonth = Field(description="Month in the system used (see month_system_reason)")
    month_amanta: LunarMonth
    month_purnimanta: LunarMonth
    month_system_reason: Literal["user", "region", "default"] = Field(
        description="user preference, the place's region, or Amanta when the region is unknown"
    )
    rahu_kaal: TimeWindow
    yamaganda: TimeWindow
    gulika_kaal: TimeWindow
    abhijit_muhurat: TimeWindow
    abhijit_auspicious: bool = Field(description="False on Wednesdays when the exception is on")
    brahma_muhurat: TimeWindow


# ---------------------------------------------------------------- transits


class TransitPosition(_Frozen):
    """A planet's sidereal transit position."""

    planet: Planet
    longitude: float
    sign: int = Field(ge=1, le=12)
    degree_in_sign: float
    nakshatra: int = Field(ge=1, le=27)
    pada: int = Field(ge=1, le=4)
    speed: float
    retrograde: bool


class NatalTransit(TransitPosition):
    """Transit position relative to the natal chart (whole-sign houses)."""

    house_from_lagna: int = Field(ge=1, le=12)
    house_from_moon: int = Field(ge=1, le=12)


class SaturnSegment(_Frozen):
    """One continuous stay of Saturn in a sign within a merged period."""

    sign: int = Field(ge=1, le=12)
    house_from_moon: int = Field(ge=1, le=12)
    inside: bool = Field(description="False for a gap where Saturn briefly left the period's signs")
    entered_retrograde: bool = Field(description="Saturn entered this sign while retrograde")
    start: datetime
    end: datetime


class SaturnPhase(_Frozen):
    """A Saturn transit period relative to the natal Moon (retrograde gaps merged)."""

    kind: Literal["sade_sati", "kantaka", "ashtama"]
    phase: int | None = Field(
        default=None, description="Sade Sati phase 1 (12th), 2 (1st), 3 (2nd)"
    )
    start: datetime
    end: datetime
    segments: tuple[SaturnSegment, ...] = Field(
        default=(), description="Sign-by-sign stays, including retrograde exits and re-entries"
    )
    retrograde_periods: tuple[TimeWindow, ...] = Field(
        default=(), description="Saturn's retrograde spans overlapping this period (clipped)"
    )


class SaturnStatus(_Frozen):
    """Sade Sati and Dhaiya at an instant."""

    at: datetime
    moon_sign: int
    sade_sati_active: bool
    sade_sati_phase: int | None
    sade_sati: SaturnPhase | None = Field(description="Current period, else the next one")
    sade_sati_phase_period: SaturnPhase | None = Field(description="Current phase span, if active")
    dhaiya_active: bool
    dhaiya: SaturnPhase | None = Field(description="Current Kantaka/Ashtama period, else the next")


class TransitReport(_Frozen):
    """Gochar against a natal chart."""

    at: datetime
    settings: ChartSettings
    positions: tuple[NatalTransit, ...]
    saturn: SaturnStatus


class Ingress(_Frozen):
    """A planet entering a sidereal sign."""

    planet: Planet
    sign: int = Field(ge=1, le=12)
    at: datetime
    retrograde: bool


class Station(_Frozen):
    """A planet turning retrograde or direct."""

    planet: Planet
    kind: Literal["retrograde", "direct"]
    at: datetime
    longitude: float


class Eclipse(_Frozen):
    """A solar or lunar eclipse (global maximum)."""

    kind: Literal["solar", "lunar"]
    type: Literal["total", "annular", "hybrid", "partial", "penumbral"]
    maximum: datetime
    sun_longitude: float
    moon_longitude: float
    nakshatra: int = Field(description="Moon's nakshatra at maximum")


# ---------------------------------------------------------------- ashtakavarga


class Ashtakavarga(_Frozen):
    """Bindus per sign (index 0 = Aries ... 11 = Pisces)."""

    bhinnashtakavarga: dict[Planet, tuple[int, ...]]
    sarvashtakavarga: tuple[int, ...]
    total: int = Field(description="Always 337")


# ---------------------------------------------------------------- matching


class MatchingSettings(_Frozen):
    """Guna Milan options (ADR 0004)."""

    nadi_cancellations: tuple[str, ...] = Field(
        default=(
            "same_nakshatra_different_sign",
            "same_sign_different_nakshatra",
            "different_pada",
        ),
        description="Enabled Nadi dosha cancellation rules",
    )
    bhakoot_cancellations: tuple[str, ...] = Field(
        default=("same_sign_lord", "friendly_sign_lords"),
        description="Enabled Bhakoot dosha cancellation rules",
    )
    display_score: Literal["raw", "after_cancellation"] = Field(
        default="raw",
        description="Which score `points`/`total` show for a cancelled Nadi/Bhakoot dosha",
    )
    manglik_houses: tuple[int, ...] = (1, 2, 4, 7, 8, 12)
    manglik_references: tuple[Literal["lagna", "moon", "venus"], ...] = ("lagna", "moon", "venus")
    manglik_cancellations: tuple[str, ...] = Field(
        default=(
            "own_or_exalted_sign",
            "leo_or_aquarius",
            "house_specific_sign",
            "jupiter_conjunct_or_aspect",
        ),
        description="Enabled per-chart Manglik cancellation rules",
    )
    cancel_manglik_if_both: bool = True


class KootaResult(_Frozen):
    """Score for one koota, with an i18n explanation key and parameters."""

    koota: Literal["varna", "vashya", "tara", "yoni", "graha_maitri", "gana", "bhakoot", "nadi"]
    points: float = Field(description="Displayed score (raw or after cancellation, per settings)")
    raw_score: float = Field(description="Score before any dosha cancellation")
    score_after_cancellation: float = Field(description="Full points if the dosha is cancelled")
    max_points: float
    explanation_key: str = Field(description="i18n key, e.g. matching.nadi.same")
    params: dict[str, str] = Field(description="Values for the i18n message (keys, not text)")
    dosha: bool = False
    cancelled: bool = False
    cancellation_keys: tuple[str, ...] = ()


class ManglikResult(_Frozen):
    """Manglik (Kuja) dosha for one chart."""

    manglik: bool = Field(description="Present and not cancelled")
    present: bool = Field(description="Mars in a Manglik house from at least one reference")
    severity: Literal["none", "mild", "strong"] = Field(
        description="none: not present; mild: from one reference; strong: from two or three "
        "(before cancellations)"
    )
    status_key: str = Field(description="Calm i18n wording key, e.g. manglik.status.mild")
    from_references: tuple[str, ...]
    mars_houses: dict[str, int] = Field(description="Mars's house from each reference")
    cancelled: bool
    cancellation_keys: tuple[str, ...]


class MatchingResult(_Frozen):
    """Ashtakoota Guna Milan (36 points) and Manglik check."""

    settings: MatchingSettings
    tables_version: str = Field(description="Version of the Vashya/Yoni/Gana data tables")
    total: float = Field(description="Displayed total (per settings.display_score)")
    total_raw: float
    total_after_cancellation: float
    max_total: float = 36.0
    kootas: tuple[KootaResult, ...]
    bride_manglik: ManglikResult
    groom_manglik: ManglikResult
    manglik_cancelled_by_both: bool
    verdict_key: str = Field(description="i18n key, e.g. matching.verdict.good")
    flags: tuple[str, ...] = Field(
        description="Always present for an uncancelled Nadi or Bhakoot dosha, whatever the total"
    )


# ---------------------------------------------------------------- lifetime (birth-chart reports)


class SadeSatiCycle(_Frozen):
    """One Sade Sati (Saturn in the 12th, 1st and 2nd from the natal Moon)."""

    number: int = Field(ge=1, description="1 = first cycle after birth")
    start: datetime
    end: datetime
    phases: tuple[SaturnPhase, ...] = Field(description="Phases 1-3 (they can overlap at stations)")
    age_start: float
    age_end: float


class DhaiyaPeriod(_Frozen):
    """Kantaka (Saturn 4th from the Moon) or Ashtama (8th) Shani."""

    kind: Literal["kantaka", "ashtama"]
    start: datetime
    end: datetime
    age_start: float
    age_end: float


class KeyEvent(_Frozen):
    """A major astrological event in a life (dasha changes, returns, transits
    over natal points, eclipses on natal points)."""

    kind: Literal[
        "maha_dasha", "antar_dasha", "sade_sati_start", "saturn_return", "jupiter_return",
        "nodes_return", "jupiter_over_moon", "jupiter_over_lagna", "saturn_over_lagna",
        "eclipse_on_point",
    ]  # fmt: skip
    start: datetime
    end: datetime | None = None
    planets: tuple[str, ...]
    ref: Literal["lagna", "moon", "sun"] | None = None
    sign: int | None = Field(default=None, ge=1, le=12)
    path: tuple[str, ...] = Field(default=(), description="Dasha lords, Maha first")
    eclipse_type: str | None = None
    intensity: Literal["major", "moderate", "minor"]
    age: float


class Lifetime(_Frozen):
    """Sade Sati cycles and Dhaiya from birth to ``years``, and key events
    (dasha changes, returns and Sade Sati starts over the whole life; Antar
    dashas, Jupiter/Saturn over natal points and eclipses within ``window``
    years of ``as_of``)."""

    as_of: datetime
    years: int
    window_years: int
    sade_sati: tuple[SadeSatiCycle, ...]
    current_sade_sati: int | None = Field(description="Cycle number running at as_of")
    dhaiya: tuple[DhaiyaPeriod, ...]
    events: tuple[KeyEvent, ...]
