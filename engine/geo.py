"""Place search and birth-time resolution.

Two independent parts:

* :func:`resolve_birth_moment` turns a local wall-clock birth time into UTC and
  a Julian Day using IANA tzdata (historical offsets included), flagging DST
  gaps/overlaps and pre-1955 Indian local-time ambiguity.
* :class:`PlaceIndex` / :func:`search_places` search the offline GeoNames
  ``cities500`` index built by ``scripts/build_place_index.py`` (English and
  Hindi names; any language in the index works without code changes).

Pure: reads only static data files; no network, database, clock or randomness.
"""

from __future__ import annotations

import gzip
import json
import math
import threading
import unicodedata
from bisect import bisect_left
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import swisseph as swe

from engine.models import BirthMoment, PlaceResult

DEFAULT_INDEX_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "places" / "places_index.jsonl.gz"
)
INDEX_FORMAT = 1

# Reference instants used to learn a zone's "modern" offsets (standard + DST).
_REFERENCE_INSTANTS = (datetime(2000, 1, 15, 12), datetime(2000, 7, 15, 12))  # noqa: DTZ001
_INDIA_ZONES = frozenset({"Asia/Kolkata", "Asia/Calcutta"})
# Bombay kept its own local time (UTC+4:51) until 1955; Calcutta (UTC+5:53:20)
# until 1948. tzdata maps all of India to IST/war time, so flag these dates.
_INDIA_LOCAL_TIME_UNTIL = date(1955, 1, 1)


# ================================================================ time


def _zone(tz_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(tz_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError(f"unknown IANA time zone: {tz_name!r}") from exc


def _round_trips(local: datetime, tz: ZoneInfo) -> bool:
    """True if ``local`` (with its fold) is a real wall-clock time in ``tz``."""
    aware = local.replace(tzinfo=tz)
    back = aware.astimezone(UTC).astimezone(tz)
    return back.replace(tzinfo=None) == local.replace(fold=0)


def julian_day_ut(utc: datetime) -> float:
    """Julian Day (UT1) for an aware UTC datetime, via Swiss Ephemeris ``utc_to_jd``.

    ``utc_to_jd`` applies the leap-second table (UTC -> UT1 differs by < 0.9 s).
    """
    u = utc.astimezone(UTC)
    seconds = u.second + u.microsecond / 1_000_000
    _jd_et, jd_ut = swe.utc_to_jd(u.year, u.month, u.day, u.hour, u.minute, seconds, swe.GREG_CAL)
    return float(jd_ut)


def datetime_from_jd(jd_ut: float) -> datetime:
    """Aware UTC datetime for a Julian Day (UT1), via ``swe.jdut1_to_utc``
    (inverse of :func:`julian_day_ut`), to the microsecond."""
    y, mo, d, h, mi, s = swe.jdut1_to_utc(jd_ut, swe.GREG_CAL)
    base = datetime(int(y), int(mo), int(d), int(h), int(mi), tzinfo=UTC)
    return base + timedelta(microseconds=round(float(s) * 1_000_000))


def resolve_birth_moment(
    local_date: date,
    local_time: time,
    tz_name: str,
    manual_utc_offset: timedelta | None = None,
) -> BirthMoment:
    """Resolve a local birth date/time to UTC and Julian Day.

    * ``manual_utc_offset`` (local = UTC + offset) overrides tzdata entirely,
      e.g. ``timedelta(hours=4, minutes=51)`` for Bombay Time before 1955.
    * Ambiguous times (clocks set back) use the **first** occurrence
      (``fold=0``); the second is returned in ``alternate_utc_datetime``.
    * Non-existent times (clocks set forward) use the offset in force **before**
      the transition (PEP 495 ``fold=0``); the post-transition reading is in
      ``alternate_utc_datetime``. Both cases are flagged, never silently fixed.
    """
    tz = _zone(tz_name)
    local = datetime.combine(local_date, local_time.replace(tzinfo=None, fold=0))

    first = local.replace(fold=0)
    second = local.replace(fold=1)
    off0 = first.replace(tzinfo=tz).utcoffset()
    off1 = second.replace(tzinfo=tz).utcoffset()
    assert off0 is not None and off1 is not None  # noqa: S101 (ZoneInfo always returns one)

    dst_ambiguous = dst_nonexistent = False
    alternate: datetime | None = None
    if off0 != off1:
        if _round_trips(first, tz):
            dst_ambiguous = True
        else:
            dst_nonexistent = True
        alternate = (local - off1).replace(tzinfo=UTC)

    if manual_utc_offset is not None:
        offset = manual_utc_offset
        alternate = None
    else:
        offset = off0
    utc = (local - offset).replace(tzinfo=UTC)

    modern = {ref.replace(tzinfo=tz).utcoffset() for ref in _REFERENCE_INSTANTS}
    india_warning = tz_name in _INDIA_ZONES and local_date < _INDIA_LOCAL_TIME_UNTIL

    return BirthMoment(
        local_datetime=local,
        tz_name=tz_name,
        utc_datetime=utc,
        utc_offset=offset,
        jd_ut=julian_day_ut(utc),
        dst_ambiguous=dst_ambiguous,
        dst_nonexistent=dst_nonexistent,
        historical_offset_used=manual_utc_offset is None and off0 not in modern,
        manual_offset_used=manual_utc_offset is not None,
        india_local_time_warning=india_warning,
        alternate_utc_datetime=alternate,
    )


# ================================================================ places


def normalize_name(text: str) -> str:
    """Normalise a place name for matching.

    NFKC + casefold; strips accents from Latin letters only (combining marks in
    Devanagari and other Indic scripts carry vowels and must be kept); collapses
    punctuation and whitespace to single spaces.
    """
    text = unicodedata.normalize("NFKC", text).casefold()
    out: list[str] = []
    for ch in unicodedata.normalize("NFD", text):
        if unicodedata.combining(ch) and out and out[-1].isascii():
            continue  # accent on a Latin letter
        cat = unicodedata.category(ch)
        if cat[0] in "PSZ" or ch in "\t\n":
            out.append(" ")
        else:
            out.append(ch)
    return " ".join(unicodedata.normalize("NFC", "".join(out)).split())


@dataclass(frozen=True, slots=True)
class _Place:
    geoname_id: int
    name: str
    display: dict[str, str]
    admin1: str | None
    country_code: str
    lat: float
    lng: float
    population: int
    tz_geonames: str


# Match tiers (lower ranks first).
_EXACT, _PREFIX, _WORD_EXACT, _WORD_PREFIX = 0, 1, 2, 3


class PlaceIndex:
    """In-memory prefix index over the GeoNames place file.

    The file is gzip JSON lines: a header object (format, languages, admin1 and
    country names per language) followed by one object per place.
    """

    def __init__(self, path: Path) -> None:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            header: dict[str, Any] = json.loads(f.readline())
            if header.get("format") != INDEX_FORMAT:
                raise ValueError(f"{path}: unsupported place index format {header.get('format')}")
            self.languages: tuple[str, ...] = tuple(header["languages"])
            self._admin1: dict[str, dict[str, str]] = header["admin1"]
            self._countries: dict[str, dict[str, str]] = header["countries"]
            places: list[_Place] = []
            keys: list[tuple[str, int, int, str]] = []
            for line in f:
                rec = json.loads(line)
                idx = len(places)
                places.append(
                    _Place(
                        geoname_id=rec["id"],
                        name=rec["name"],
                        display=rec["display"],
                        admin1=rec["a1"],
                        country_code=rec["cc"],
                        lat=rec["lat"],
                        lng=rec["lng"],
                        population=rec["pop"],
                        tz_geonames=rec["tz"],
                    )
                )
                for alias in {rec["name"], *rec["names"]}:
                    norm = normalize_name(alias)
                    if not norm:
                        continue
                    keys.append((norm, idx, _EXACT, alias))
                    words = norm.split(" ")
                    for i in range(1, len(words)):
                        keys.append((" ".join(words[i:]), idx, _WORD_EXACT, alias))
        keys.sort()
        self._grid_cache: dict[tuple[int, int], list[int]] | None = None
        self._by_id: dict[int, int] | None = None
        self._places = places
        self._keys = keys
        self._key_strings = [k[0] for k in keys]
        self._admin_norm = {
            code: {normalize_name(n) for n in names.values()}
            for code, names in self._admin1.items()
        }
        self._country_norm = {
            code: {normalize_name(n) for n in names.values()} | {code.casefold()}
            for code, names in self._countries.items()
        }

    def __len__(self) -> int:
        return len(self._places)

    def _grid(self) -> dict[tuple[int, int], list[int]]:
        if self._grid_cache is None:
            grid: dict[tuple[int, int], list[int]] = {}
            for i, p in enumerate(self._places):
                grid.setdefault((math.floor(p.lat), math.floor(p.lng)), []).append(i)
            self._grid_cache = grid
        return self._grid_cache

    def nearest_region(self, lat: float, lng: float, max_km: float = 75.0) -> str | None:
        """Region code ("IN.36") of the nearest indexed place within ``max_km``;
        None if there is none (e.g. at sea or in an unindexed area)."""
        grid = self._grid()
        cy, cx = math.floor(lat), math.floor(lng)
        best: tuple[float, int] | None = None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for i in grid.get((cy + dy, cx + dx), ()):
                    p = self._places[i]
                    d = _haversine_km(lat, lng, p.lat, p.lng)
                    if best is None or d < best[0]:
                        best = (d, i)
        if best is None or best[0] > max_km:
            return None
        place = self._places[best[1]]
        return f"{place.country_code}.{place.admin1}" if place.admin1 else None

    def _qualifies(self, place: _Place, qualifiers: list[str]) -> bool:
        names = self._admin_norm.get(f"{place.country_code}.{place.admin1}", set())
        names = names | self._country_norm.get(place.country_code, set())
        return all(any(n.startswith(q) for n in names) for q in qualifiers)

    @staticmethod
    def _localized(names: dict[str, str], lang: str, default: str) -> str:
        return names.get(lang) or names.get("en") or default

    def _result(self, place: _Place, alias: str, lang: str) -> PlaceResult:
        admin_names = self._admin1.get(f"{place.country_code}.{place.admin1}")
        return PlaceResult(
            geoname_id=place.geoname_id,
            name=self._localized(place.display, lang, place.name),
            matched_name=alias,
            admin1=self._localized(admin_names, lang, "") or None if admin_names else None,
            country_code=place.country_code,
            region=f"{place.country_code}.{place.admin1}" if place.admin1 else None,
            country=self._localized(
                self._countries.get(place.country_code, {}), lang, place.country_code
            ),
            latitude=place.lat,
            longitude=place.lng,
            timezone=timezone_at(place.lat, place.lng) or place.tz_geonames,
            population=place.population,
        )

    def place(self, geoname_id: int, lang: str = "en") -> PlaceResult | None:
        """The place with this GeoNames id, or None."""
        if self._by_id is None:
            self._by_id = {p.geoname_id: i for i, p in enumerate(self._places)}
        idx = self._by_id.get(geoname_id)
        if idx is None:
            return None
        place = self._places[idx]
        return self._result(place, place.name, lang)

    def search(self, query: str, lang: str = "en", limit: int = 10) -> list[PlaceResult]:
        """Ranked search: exact name, then name prefix, then word matches;
        ties broken by population (desc), name, geoname id.

        ``"Lucknow, Uttar"`` restricts results to admin regions / countries
        whose name starts with the text after the comma.
        """
        parts = [normalize_name(p) for p in query.split(",")]
        q, qualifiers = parts[0], [p for p in parts[1:] if p]
        if not q or limit <= 0:
            return []

        best: dict[int, tuple[int, str]] = {}
        start = bisect_left(self._key_strings, q)
        for key, idx, tier, alias in self._keys[start:]:
            if not key.startswith(q):
                break
            rank = tier if key == q else tier + 1
            prev = best.get(idx)
            if prev is None or rank < prev[0]:
                best[idx] = (rank, alias)

        ranked = sorted(
            best.items(),
            key=lambda kv: (
                kv[1][0],
                -self._places[kv[0]].population,
                self._places[kv[0]].name,
                self._places[kv[0]].geoname_id,
            ),
        )
        results: list[PlaceResult] = []
        for idx, (_rank, alias) in ranked:
            place = self._places[idx]
            if qualifiers and not self._qualifies(place, qualifiers):
                continue
            results.append(self._result(place, alias, lang))
            if len(results) >= limit:
                break
        return results


_index_lock = threading.Lock()
_default_index: PlaceIndex | None = None
_tzf_lock = threading.Lock()
_tzf: Any = None


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def load_place_index(path: Path | None = None) -> PlaceIndex:
    """Return the default place index, loading it on first use (thread-safe)."""
    global _default_index  # noqa: PLW0603
    if path is not None:
        return PlaceIndex(path)
    with _index_lock:
        if _default_index is None:
            if not DEFAULT_INDEX_PATH.exists():
                raise FileNotFoundError(
                    f"{DEFAULT_INDEX_PATH} missing: run scripts/fetch_data.py then "
                    "scripts/build_place_index.py"
                )
            _default_index = PlaceIndex(DEFAULT_INDEX_PATH)
        return _default_index


def timezone_at(lat: float, lng: float) -> str | None:
    """IANA time zone for a coordinate (offline, timezonefinder)."""
    global _tzf  # noqa: PLW0603
    with _tzf_lock:
        if _tzf is None:
            from timezonefinder import TimezoneFinder  # heavy import, done lazily

            _tzf = TimezoneFinder()
        tz = _tzf.timezone_at(lng=lng, lat=lat)
    return str(tz) if tz else None


def search_places(
    query: str, lang: str = "en", limit: int = 10, index: PlaceIndex | None = None
) -> list[PlaceResult]:
    """Search places by name in any indexed language (see :meth:`PlaceIndex.search`)."""
    return (index or load_place_index()).search(query, lang=lang, limit=limit)
