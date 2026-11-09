#!/usr/bin/env python3
"""Convert a hand-filled reference CSV into tests/golden/charts_d1.json.

    uv run python scripts/import_reference_csv.py my_charts.csv
    uv run python scripts/import_reference_csv.py my_charts.csv --dry-run
    uv run python scripts/import_reference_csv.py my_charts.csv --dashas my_dashas.csv
    uv run python scripts/import_reference_csv.py --panchang my_panchang.csv
    uv run python scripts/import_reference_csv.py --matching my_matching.csv
    uv run python scripts/import_reference_csv.py --ashtakavarga my_av.csv

Start from tests/golden/reference_template.csv. One row per chart. Rows whose
``id`` starts with ``#`` are ignored (the template's example row). Cases are
merged into charts_d1.json by ``id`` (a CSV row replaces an existing case
with the same id).

Accepted formats
  date        YYYY-MM-DD                      time       HH:MM or HH:MM:SS (24h, local)
  lat / lng   26.8467 | 26°51'N | 80 57 E     tz         IANA name, e.g. Asia/Kolkata
  utc_offset  blank, or +05:30 / +04:51 / +05:53:20 (overrides tz rules)
  ayanamsa    lahiri | raman | kp | true_chitra     node_type  mean | true
  *_sign      1-12, English (Aries) or Sanskrit (Mesha) name
  *_dms       degrees WITHIN the sign: 15°23'45" | 15:23:45 | 15 23 45.6 | 15d23m45s
              (a trailing R / (R) for retrograde is ignored)
  *_nakshatra 1-27 or name (Ashwini, Aswini, Purva Phalguni, Poorvaphalguni ...)
  *_pada      1-4
  *_d9_sign, *_d10_sign   optional Navamsa / Dasamsa sign (same formats as *_sign)
  dasha_year_days         optional, days per dasha year the software used (default 365.25)
  sav, bav_sun ... bav_saturn   optional Ashtakavarga: 12 bindus Aries..Pisces, e.g.
                          "28 30 25 31 27 29 26 32 24 30 28 27"
Leave all cells of a body blank to skip it (Ketu is optional).

Dasha CSV (tests/golden/dasha_reference_template.csv), one row per period:
  chart_id    id of a chart in the chart CSV or already in charts_d1.json
  level       maha | antar
  maha        Mahadasha lord (Jupiter, Guru, Ju ...)
  antar       Antardasha lord (antar rows only)
  start       YYYY-MM-DD | YYYY-MM-DD HH:MM | YYYY-MM-DD HH:MM:SS
  start_tz    local (default: the chart's time zone / utc_offset) | utc
All dasha rows for a chart replace that chart's previous dasha rows.

Panchang CSV (tests/golden/panchang_reference_template.csv), one row per date/place:
  times       HH:MM[:SS] on the row's date, "HH:MM +1" for the next day, or
              "YYYY-MM-DD HH:MM" (all local to tz)
  tithi       "Shukla Panchami", "Krishna 5", "Purnima", "Amavasya" or 1-30
  nakshatra / yoga / karana   names (common spellings) or numbers (karana: name only)
  each *_end  when the element prevailing at sunrise ends

Matching CSV (tests/golden/matching_reference_template.csv): bride_* and
groom_* birth details, total, the eight koota scores and bride/groom_manglik
(yes/no/blank).
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import UTC, date, datetime, timedelta, timezone
from datetime import time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.constants import (  # noqa: E402
    MOVABLE_KARANAS,
    NAKSHATRA_KEYS,
    SIGN_KEYS,
    YOGA_KEYS,
)
from tests.golden.schema import (  # noqa: E402
    BODIES,
    CHARTS_D1,
    ExpectedBody,
    ExpectedDasha,
    ExpectedElement,
    ExpectedMatching,
    ExpectedPanchang,
    GoldenCase,
    GoldenInput,
    MatchingCase,
    PanchangCase,
    PanchangInput,
    load_cases,
    load_matching_cases,
    load_panchang_cases,
    save_cases,
    save_matching_cases,
    save_panchang_cases,
)

BASE_COLUMNS = (
    "id",
    "name",
    "date",
    "time",
    "place",
    "lat",
    "lng",
    "tz",
    "utc_offset",
    "ayanamsa",
    "node_type",
    "source",
    "notes",
)
OPTIONAL_COLUMNS = ("dasha_year_days",)
BODY_FIELDS = ("sign", "dms", "nakshatra", "pada")
VARGA_DIVISIONS = (9, 10)
COLUMNS = (
    BASE_COLUMNS
    + OPTIONAL_COLUMNS
    + tuple(f"{b}_{f}" for b in BODIES for f in BODY_FIELDS)
    + tuple(f"{b}_d{n}_sign" for b in BODIES for n in VARGA_DIVISIONS)
)
BAV_PLANETS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
AV_COLUMNS = ("sav", *(f"bav_{p}" for p in BAV_PLANETS))
COLUMNS = COLUMNS + AV_COLUMNS
DASHA_COLUMNS = ("chart_id", "level", "maha", "antar", "start", "start_tz")
PANCHANG_COLUMNS = (
    "id", "date", "city", "lat", "lng", "tz", "ayanamsa", "sunrise_definition", "source", "notes",
    "sunrise", "sunset", "tithi", "tithi_end", "nakshatra", "nakshatra_end", "yoga", "yoga_end",
    "karana", "karana_end", "rahu_kaal_start", "rahu_kaal_end",
)  # fmt: skip
AV_FILE_COLUMNS = (
    "id", "name", "date", "time", "place", "lat", "lng", "tz", "utc_offset", "ayanamsa",
    "node_type", "source", "notes", *AV_COLUMNS,
)  # fmt: skip
KOOTAS = ("varna", "vashya", "tara", "yoni", "graha_maitri", "gana", "bhakoot", "nadi")
_BIRTH_FIELDS = ("date", "time", "lat", "lng", "tz", "utc_offset")
MATCHING_COLUMNS = (
    "id", "source", "notes", "ayanamsa",
    *(f"bride_{f}" for f in _BIRTH_FIELDS), *(f"groom_{f}" for f in _BIRTH_FIELDS),
    "total", *KOOTAS, "bride_manglik", "groom_manglik",
)  # fmt: skip

PLANET_ALIASES: dict[str, str] = {}
for key, names in {
    "sun": "sun surya ravi su",
    "moon": "moon chandra chandr soma mo",
    "mars": "mars mangal mangala kuja ma",
    "mercury": "mercury budh budha me",
    "jupiter": "jupiter guru brihaspati ju",
    "venus": "venus shukra shukr sukra ve",
    "saturn": "saturn shani sani sa",
    "rahu": "rahu ra",
    "ketu": "ketu ke",
}.items():
    for n in names.split():
        PLANET_ALIASES[n] = key


class RowError(ValueError):
    """A problem in one CSV cell."""


def _canon(text: str) -> str:
    """Spelling-tolerant key: letters only, common transliteration variants folded."""
    s = re.sub(r"[^a-z]", "", text.lower())
    for a, b in (("aa", "a"), ("oo", "u"), ("ee", "i"), ("sh", "s"), ("th", "t"), ("w", "v")):
        s = s.replace(a, b)
    return s


SIGN_ALIASES: dict[str, int] = {}
for i, key in enumerate(SIGN_KEYS, 1):
    SIGN_ALIASES[_canon(key)] = i
for i, names in enumerate(
    (
        "mesha mesh ar",
        "vrishabha vrishabh vrisha vrishab ta",
        "mithuna mithun ge",
        "karka karkataka kark cn",
        "simha singh le",
        "kanya vi",
        "tula li",
        "vrischika vrishchika vrishchik vrishchika sc",
        "dhanu dhanus dhanush sg sa",
        "makara makar cp",
        "kumbha kumbh aq",
        "meena mina meen pi",
    ),
    1,
):
    for n in names.split():
        SIGN_ALIASES[_canon(n)] = i

NAKSHATRA_ALIASES: dict[str, int] = {}
for i, key in enumerate(NAKSHATRA_KEYS, 1):
    NAKSHATRA_ALIASES[_canon(key)] = i
for i, names in enumerate(
    (
        "aswini ashvini asvini",
        "bharni",
        "kritika krithika karthika kartika",
        "rohini",
        "mrigasira mrigshira mrigasirsha mrigashirsha mrigasheersha mrigsira",
        "aridra arudra adra",
        "punarvasu punarpusam",
        "pushyami pusya pushyam pusam",
        "aslesha ashlesa ayilyam",
        "makha makam",
        "purvaphalguni poorvaphalguni pubba purvaphalgun",
        "uttaraphalguni uttaraphalgun uttiram",
        "hastha",
        "chithra",
        "svati swathi",
        "visakha vishaka visakam",
        "anusham",
        "jyeshta jyestha kettai",
        "moola mulam moolam",
        "purvashadha purvasadha poorvashadha purvaashadha pooradam",
        "uttarashadha uttarasadha uttaraashadha uttaradam",
        "sravana shravan sravanam tiruvonam",
        "dhanishtha dhanista shravishtha avittam",
        "satabhisha shatabhishak shatataraka sadayam",
        "purvabhadrapada poorvabhadrapada purvabhadra poorvabhadra purattathi",
        "uttarabhadrapada uttarabhadra uttarattathi",
        "revathi",
    ),
    1,
):
    for n in names.split():
        NAKSHATRA_ALIASES[_canon(n)] = i


def parse_sign(text: str) -> int:
    """Sign number from a number or name."""
    t = text.strip()
    if t.isdigit() and 1 <= int(t) <= 12:
        return int(t)
    if (n := SIGN_ALIASES.get(_canon(t))) is not None:
        return n
    raise RowError(f"unknown sign {text!r}")


def parse_nakshatra(text: str) -> int:
    """Nakshatra number from a number or name."""
    t = text.strip()
    if t.isdigit() and 1 <= int(t) <= 27:
        return int(t)
    if (n := NAKSHATRA_ALIASES.get(_canon(t))) is not None:
        return n
    raise RowError(f"unknown nakshatra {text!r}")


_NUM = re.compile(r"\d+(?:\.\d+)?")


def parse_dms(text: str) -> tuple[float, float]:
    """Degrees within sign and the reference precision in arc-seconds."""
    t = re.sub(r"\(?\s*R\s*\)?\s*$", "", text.strip(), flags=re.IGNORECASE)
    parts = _NUM.findall(t)
    if not 1 <= len(parts) <= 3:
        raise RowError(f"cannot read degrees {text!r}")
    nums = [float(p) for p in parts] + [0.0] * (3 - len(parts))
    d, m, s = nums
    if any(p.count(".") for p in parts[:-1]) or m >= 60 or s >= 60:
        raise RowError(f"bad D M S value {text!r}")
    deg = d + m / 60 + s / 3600
    if deg >= 30:
        raise RowError(f"{text!r} is >= 30°: give degrees within the sign, not absolute longitude")
    last = parts[-1]
    decimals = len(last.split(".")[1]) if "." in last else 0
    precision = {1: 3600.0, 2: 60.0, 3: 1.0}[len(parts)] / (10**decimals)
    return deg, precision


def parse_coord(text: str, positive: str, negative: str) -> float:
    """Decimal degrees from ``26.85``, ``-74.0``, ``26°51'N`` or ``74 0 W``."""
    t = text.strip().upper()
    if not t:
        raise RowError("missing coordinate")
    hemi = re.search(rf"[{positive}{negative}]", t)
    if hemi is None:
        return float(t)
    nums = [float(x) for x in _NUM.findall(t)] + [0.0, 0.0]
    value = nums[0] + nums[1] / 60 + nums[2] / 3600
    return -value if hemi.group() == negative else value


def parse_row(row: dict[str, str]) -> GoldenCase:
    """Validate one CSV row into a GoldenCase."""
    g = {k: (v or "").strip() for k, v in row.items() if k}
    expected: dict[str, ExpectedBody] = {}
    for body in BODIES:
        cells = [g.get(f"{body}_{f}", "") for f in BODY_FIELDS]
        varga_cells = {n: g.get(f"{body}_d{n}_sign", "") for n in VARGA_DIVISIONS}
        if not any(cells):
            if any(varga_cells.values()):
                raise RowError(f"{body}: D9/D10 given but D1 sign and dms are blank")
            continue
        sign_txt, dms_txt, nak_txt, pada_txt = cells
        if not sign_txt or not dms_txt:
            raise RowError(f"{body}: sign and dms are both required")
        try:
            sign = parse_sign(sign_txt)
            deg, precision = parse_dms(dms_txt)
            expected[body] = ExpectedBody(
                sign=sign,
                longitude=(sign - 1) * 30 + deg,
                precision_arcsec=precision,
                nakshatra=parse_nakshatra(nak_txt) if nak_txt else None,
                pada=int(pada_txt) if pada_txt else None,
                vargas={n: parse_sign(v) for n, v in varga_cells.items() if v},
            )
        except (RowError, ValueError) as exc:
            raise RowError(f"{body}: {exc}") from exc
    if not expected:
        raise RowError("no body values filled in")
    return GoldenCase(
        id=g["id"],
        name=g.get("name", ""),
        place=g.get("place", ""),
        source=g.get("source") or "unspecified",
        notes=g.get("notes", ""),
        input=GoldenInput(
            date=g["date"],
            time=g["time"],
            tz=g["tz"],
            lat=parse_coord(g["lat"], "N", "S"),
            lng=parse_coord(g["lng"], "E", "W"),
            utc_offset=g.get("utc_offset") or None,
            ayanamsa=(g.get("ayanamsa") or "lahiri").lower(),
            node_type=(g.get("node_type") or "mean").lower(),
        ),
        expected=expected,
        dasha_year_days=float(g.get("dasha_year_days") or 365.25),
        ashtakavarga={
            col.removeprefix("bav_"): parse_bindus(g[col]) for col in AV_COLUMNS if g.get(col)
        },
    )


def parse_bindus(text: str) -> list[int]:
    """12 bindu counts, Aries first, separated by spaces/commas."""
    nums = [int(x) for x in re.findall(r"\d+", text)]
    if len(nums) != 12:
        raise RowError(f"expected 12 bindu values, got {len(nums)} in {text!r}")
    return nums


def parse_planet(text: str) -> str:
    """Planet key from English/Sanskrit names or 2-letter abbreviations."""
    key = PLANET_ALIASES.get(re.sub(r"[^a-z]", "", text.lower()))
    if key is None:
        raise RowError(f"unknown planet {text!r}")
    return key


def _parse_offset(text: str) -> timedelta:
    sign = -1 if text.startswith("-") else 1
    parts = [int(x) for x in text[1:].split(":")] + [0]
    return sign * timedelta(hours=parts[0], minutes=parts[1], seconds=parts[2])


def parse_dasha_start(text: str, start_tz: str, case: GoldenCase) -> tuple[datetime, float]:
    """Aware UTC start and its precision in seconds."""
    t = text.strip().replace("T", " ")
    parsed: tuple[datetime, float] | None = None
    for fmt, resolution in (
        ("%Y-%m-%d %H:%M:%S", 1.0),
        ("%Y-%m-%d %H:%M", 60.0),
        ("%Y-%m-%d", 86400.0),
    ):
        try:
            parsed = (datetime.strptime(t, fmt), resolution)  # noqa: DTZ007 (zone applied below)
            break
        except ValueError:
            continue
    if parsed is None:
        raise RowError(f"cannot read start {text!r} (use YYYY-MM-DD[ HH:MM[:SS]])")
    naive, precision = parsed
    tz_mode = (start_tz or "local").strip().lower()
    if tz_mode == "utc":
        aware = naive.replace(tzinfo=UTC)
    elif tz_mode == "local":
        if case.input.utc_offset:
            aware = naive.replace(tzinfo=timezone(_parse_offset(case.input.utc_offset)))
        else:
            aware = naive.replace(tzinfo=ZoneInfo(case.input.tz))
    else:
        raise RowError(f"start_tz must be 'local' or 'utc', got {start_tz!r}")
    return aware.astimezone(UTC), precision


def read_dasha_csv(path: Path, cases: dict[str, GoldenCase]) -> dict[str, list[ExpectedDasha]]:
    """Dasha rows grouped by chart id; raises SystemExit listing all errors."""
    out: dict[str, list[ExpectedDasha]] = {}
    errors: list[str] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in DASHA_COLUMNS[:-1] if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"{path}: missing columns {missing}")
        for line_no, row in enumerate(reader, start=2):
            g = {k: (v or "").strip() for k, v in row.items() if k}
            cid = g.get("chart_id", "")
            if not cid or cid.startswith("#"):
                continue
            try:
                case = cases.get(cid)
                if case is None:
                    raise RowError(f"no chart with id {cid!r}")
                level = g.get("level", "").lower()
                if level not in ("maha", "antar"):
                    raise RowError(f"level must be maha or antar, got {level!r}")
                antar = parse_planet(g["antar"]) if level == "antar" else None
                start, precision = parse_dasha_start(g["start"], g.get("start_tz", ""), case)
                out.setdefault(cid, []).append(
                    ExpectedDasha(
                        level=level,
                        maha=parse_planet(g["maha"]),
                        antar=antar,
                        start=start,
                        precision_seconds=precision,
                    )
                )
            except (RowError, ValueError, KeyError) as exc:
                errors.append(f"line {line_no} (chart_id={cid}): {exc}")
    if errors:
        raise SystemExit("dasha CSV errors:\n  " + "\n  ".join(errors))
    return out


_TITHI_ALIASES = {
    1: "pratipada pratipat padyami prathama padva",
    2: "dwitiya dvitiya dwiteeya vidiya",
    3: "tritiya trutiya tadiya teej",
    4: "chaturthi chauth chavithi",
    5: "panchami",
    6: "shashthi shashti sashti chhath",
    7: "saptami",
    8: "ashtami",
    9: "navami",
    10: "dashami dasami",
    11: "ekadashi ekadasi",
    12: "dwadashi dvadashi dwadasi",
    13: "trayodashi thrayodashi triodashi",
    14: "chaturdashi chaturdasi",
}
TITHI_BASE = {_canon(n): i for i, names in _TITHI_ALIASES.items() for n in names.split()}
YOGA_ALIASES = {_canon(k): i for i, k in enumerate(YOGA_KEYS, 1)} | {
    _canon(n): i
    for i, names in {
        1: "vishkumbha viskambha", 3: "ayushmaan", 6: "atigand", 7: "sukarman", 8: "dhruti",
        9: "shool", 13: "vyaghat", 14: "harshan", 17: "vyatipat", 18: "variyan", 19: "parigh",
        23: "shubh", 24: "shukl", 25: "brahm", 26: "aindra", 27: "vaidhrti",
    }.items()
    for n in names.split()
}  # fmt: skip
KARANA_ALIASES = {
    _canon(k): k for k in (*MOVABLE_KARANAS, "kimstughna", "shakuni", "chatushpada", "naga")
} | {_canon("kinstughna"): "kimstughna", _canon("vanij"): "vanija", _canon("nagava"): "naga"}


def parse_tithi(text: str) -> int:
    """Tithi number 1-30 from "Shukla Panchami", "Krishna 5", "Purnima", "Amavasya" or 1-30."""
    t = text.strip().lower()
    if t.isdigit() and 1 <= int(t) <= 30:
        return int(t)
    c = _canon(t)
    if c.startswith(("purnim", "purnam", "pournam")):
        return 15
    if c.startswith("amavas"):
        return 30
    words = re.findall(r"[a-z]+|\d+", t)
    paksha = next(
        (
            w
            for w in words
            if _canon(w) in ("sukla", "suddha", "sudi", "krisna", "krsna", "vadi", "bahula")
        ),
        None,
    )
    if paksha is None:
        raise RowError(f"tithi {text!r} needs a paksha (Shukla/Krishna) or a number 1-30")
    offset = 0 if _canon(paksha) in ("sukla", "suddha", "sudi") else 15
    rest = [w for w in words if w != paksha]
    for w in rest:
        if w.isdigit() and 1 <= int(w) <= 14:
            return offset + int(w)
        if (n := TITHI_BASE.get(_canon(w))) is not None:
            return offset + n
    raise RowError(f"unknown tithi {text!r}")


def parse_yoga(text: str) -> int:
    """Yoga number 1-27 from a name or number."""
    t = text.strip()
    if t.isdigit() and 1 <= int(t) <= 27:
        return int(t)
    if (n := YOGA_ALIASES.get(_canon(t))) is not None:
        return n
    raise RowError(f"unknown yoga {text!r}")


def parse_karana(text: str) -> str:
    """Karana key from a name."""
    if (k := KARANA_ALIASES.get(_canon(text))) is not None:
        return k
    raise RowError(f"unknown karana {text!r}")


def parse_local_time(text: str, day: str, tz: str) -> tuple[datetime, float]:
    """Aware local datetime and precision (s) from "HH:MM[:SS] [+1]" or "YYYY-MM-DD HH:MM[:SS]"."""
    t = text.strip()
    plus = 0
    if m := re.search(r"\+\s*(\d)\s*$", t):
        plus, t = int(m.group(1)), t[: m.start()].strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", t):
        day, t = t[:10], t[10:].strip(" T")
    parts = t.split(":")
    if not 2 <= len(parts) <= 3 or not all(x.isdigit() for x in parts):
        raise RowError(f"cannot read time {text!r}")
    h, mi = int(parts[0]), int(parts[1])
    sec = int(parts[2]) if len(parts) == 3 else 0
    local = datetime.combine(
        date.fromisoformat(day) + timedelta(days=plus), dtime(h, mi, sec), tzinfo=ZoneInfo(tz)
    )
    return local, 1.0 if len(parts) == 3 else 60.0


def _rows(path: Path, required: tuple[str, ...]) -> list[tuple[int, dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in required if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"{path}: missing columns {missing}")
        return [
            (n, {k: (v or "").strip() for k, v in row.items() if k})
            for n, row in enumerate(reader, start=2)
            if (row.get("id") or "").strip() and not (row.get("id") or "").strip().startswith("#")
        ]


class _PanchangRow:
    """Parses one panchang CSV row, tracking the coarsest time precision."""

    def __init__(self, g: dict[str, str]) -> None:
        self.g, self.day, self.tz = g, g["date"], g["tz"]
        self.precisions: list[float] = []

    def time(self, col: str) -> datetime | None:
        if not self.g.get(col):
            return None
        value, prec = parse_local_time(self.g[col], self.day, self.tz)
        self.precisions.append(prec)
        return value

    def element(self, name: str) -> ExpectedElement | None:
        text = self.g.get(name)
        if not text:
            return None
        end = self.time(f"{name}_end")
        if name == "karana":
            return ExpectedElement(key=parse_karana(text), end=end)
        parse = {"tithi": parse_tithi, "nakshatra": parse_nakshatra, "yoga": parse_yoga}[name]
        return ExpectedElement(number=parse(text), end=end)

    def case(self, self_generated: bool) -> PanchangCase:
        g = self.g
        expected = ExpectedPanchang(
            sunrise=self.time("sunrise"),
            sunset=self.time("sunset"),
            tithi=self.element("tithi"),
            nakshatra=self.element("nakshatra"),
            yoga=self.element("yoga"),
            karana=self.element("karana"),
            rahu_kaal_start=self.time("rahu_kaal_start"),
            rahu_kaal_end=self.time("rahu_kaal_end"),
        )
        return PanchangCase(
            id=g["id"],
            source=g.get("source") or "unspecified",
            self_generated=self_generated,
            notes=g.get("notes", ""),
            input=PanchangInput(
                date=self.day,
                city=g.get("city", ""),
                lat=parse_coord(g["lat"], "N", "S"),
                lng=parse_coord(g["lng"], "E", "W"),
                tz=self.tz,
                ayanamsa=(g.get("ayanamsa") or "lahiri").lower(),
                sunrise_definition=(g.get("sunrise_definition") or "upper_limb").lower(),
            ),
            expected=expected.model_copy(
                update={"precision_seconds": max(self.precisions or [60.0])}
            ),
        )


def read_panchang_csv(path: Path, *, self_generated: bool = False) -> list[PanchangCase]:
    """Parse panchang reference rows."""
    out: list[PanchangCase] = []
    errors: list[str] = []
    for line, g in _rows(path, PANCHANG_COLUMNS[:6]):
        try:
            out.append(_PanchangRow(g).case(self_generated))
        except (RowError, ValueError, KeyError) as exc:
            errors.append(f"line {line} (id={g.get('id')}): {exc}")
    if errors:
        raise SystemExit("panchang CSV errors:\n  " + "\n  ".join(errors))
    return out


def read_ashtakavarga_csv(path: Path, existing: dict[str, GoldenCase]) -> list[GoldenCase]:
    """Charts with BAV/SAV only (e.g. from Jagannatha Hora). An existing case
    with the same id keeps its D1/dasha data and gets the Ashtakavarga added."""
    out: list[GoldenCase] = []
    errors: list[str] = []
    for line, g in _rows(path, ("id", "date", "time", "lat", "lng", "tz", "sav")):
        try:
            av = {
                col.removeprefix("bav_"): parse_bindus(g[col]) for col in AV_COLUMNS if g.get(col)
            }
            if g["id"] in existing:
                out.append(existing[g["id"]].model_copy(update={"ashtakavarga": av}))
                continue
            out.append(
                GoldenCase(
                    id=g["id"],
                    name=g.get("name", ""),
                    place=g.get("place", ""),
                    source=g.get("source") or "unspecified",
                    notes=g.get("notes", ""),
                    input=GoldenInput(
                        date=g["date"],
                        time=g["time"],
                        tz=g["tz"],
                        lat=parse_coord(g["lat"], "N", "S"),
                        lng=parse_coord(g["lng"], "E", "W"),
                        utc_offset=g.get("utc_offset") or None,
                        ayanamsa=(g.get("ayanamsa") or "lahiri").lower(),
                        node_type=(g.get("node_type") or "mean").lower(),
                    ),
                    expected={},
                    ashtakavarga=av,
                )
            )
        except (RowError, ValueError, KeyError) as exc:
            errors.append(f"line {line} (id={g.get('id')}): {exc}")
    if errors:
        raise SystemExit("Ashtakavarga CSV errors:\n  " + "\n  ".join(errors))
    return out


def _yes_no(text: str) -> bool | None:
    t = text.strip().lower()
    if not t:
        return None
    if t in ("yes", "y", "true", "1", "manglik", "haan"):
        return True
    if t in ("no", "n", "false", "0", "non-manglik", "nahi"):
        return False
    raise RowError(f"expected yes/no, got {text!r}")


def read_matching_csv(path: Path) -> list[MatchingCase]:
    """Parse matching reference rows."""
    out: list[MatchingCase] = []
    errors: list[str] = []
    for line, g in _rows(path, ("id", "bride_date", "bride_time", "groom_date", "groom_time")):
        try:

            def person(prefix: str, g: dict[str, str] = g) -> GoldenInput:
                return GoldenInput(
                    date=g[f"{prefix}_date"],
                    time=g[f"{prefix}_time"],
                    tz=g[f"{prefix}_tz"],
                    lat=parse_coord(g[f"{prefix}_lat"], "N", "S"),
                    lng=parse_coord(g[f"{prefix}_lng"], "E", "W"),
                    utc_offset=g.get(f"{prefix}_utc_offset") or None,
                    ayanamsa=(g.get("ayanamsa") or "lahiri").lower(),
                )

            out.append(
                MatchingCase(
                    id=g["id"],
                    source=g.get("source") or "unspecified",
                    notes=g.get("notes", ""),
                    bride=person("bride"),
                    groom=person("groom"),
                    expected=ExpectedMatching(
                        total=float(g["total"]) if g.get("total") else None,
                        kootas={k: float(g[k]) for k in KOOTAS if g.get(k)},
                        bride_manglik=_yes_no(g.get("bride_manglik", "")),
                        groom_manglik=_yes_no(g.get("groom_manglik", "")),
                    ),
                )
            )
        except (RowError, ValueError, KeyError) as exc:
            errors.append(f"line {line} (id={g.get('id')}): {exc}")
    if errors:
        raise SystemExit("matching CSV errors:\n  " + "\n  ".join(errors))
    return out


def read_csv(path: Path, *, self_generated: bool = False) -> list[GoldenCase]:
    """Parse every data row; raises SystemExit with all row errors listed."""
    cases: list[GoldenCase] = []
    errors: list[str] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in BASE_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"{path}: missing columns {missing}")
        for line_no, row in enumerate(reader, start=2):
            rid = (row.get("id") or "").strip()
            if not rid or rid.startswith("#"):
                continue
            try:
                case = parse_row(row)
            except (RowError, ValueError, KeyError) as exc:
                errors.append(f"line {line_no} (id={rid}): {exc}")
                continue
            if self_generated:
                case = case.model_copy(update={"self_generated": True})
            cases.append(case)
    if errors:
        raise SystemExit("CSV errors:\n  " + "\n  ".join(errors))
    ids = [c.id for c in cases]
    if dupes := sorted({i for i in ids if ids.count(i) > 1}):
        raise SystemExit(f"duplicate ids in CSV: {dupes}")
    return cases


def _merge_panchang(path: Path, self_generated: bool, dry_run: bool) -> None:
    new = read_panchang_csv(path, self_generated=self_generated)
    cases = {c.id: c for c in load_panchang_cases()} | {c.id: c for c in new}
    print(f"{len(new)} panchang case(s) read from {path}")
    if not dry_run:
        save_panchang_cases(list(cases.values()))
        print(f"wrote {len(cases)} panchang case(s)")


def _merge_matching(path: Path, dry_run: bool) -> None:
    new = read_matching_csv(path)
    cases = {c.id: c for c in load_matching_cases()} | {c.id: c for c in new}
    print(f"{len(new)} matching case(s) read from {path}")
    if not dry_run:
        save_matching_cases(list(cases.values()))
        print(f"wrote {len(cases)} matching case(s)")


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("csv", type=Path, nargs="?", help="chart reference CSV")
    p.add_argument("--dashas", type=Path, help="dasha reference CSV (long format)")
    p.add_argument("--panchang", type=Path, help="panchang reference CSV")
    p.add_argument("--matching", type=Path, help="matching reference CSV")
    p.add_argument("--ashtakavarga", type=Path, help="Ashtakavarga (BAV/SAV) reference CSV")
    p.add_argument("--out", type=Path, default=CHARTS_D1)
    p.add_argument("--self-generated", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--dry-run", action="store_true", help="validate only, do not write")
    args = p.parse_args(argv)

    if not (args.csv or args.panchang or args.matching or args.ashtakavarga):
        p.error("give a chart CSV and/or --panchang / --matching / --ashtakavarga")
    if args.panchang:
        _merge_panchang(args.panchang, args.self_generated, args.dry_run)
    if args.matching:
        _merge_matching(args.matching, args.dry_run)
    if args.ashtakavarga:
        cases = {c.id: c for c in load_cases(args.out)}
        new_av = read_ashtakavarga_csv(args.ashtakavarga, cases)
        cases.update({c.id: c for c in new_av})
        print(f"{len(new_av)} Ashtakavarga case(s) read from {args.ashtakavarga}")
        if not args.dry_run:
            save_cases(list(cases.values()), args.out)
    if not args.csv:
        return 0

    new = read_csv(args.csv, self_generated=args.self_generated)
    existing = {c.id: c for c in load_cases(args.out)}
    replaced = [c.id for c in new if c.id in existing]
    existing.update({c.id: c for c in new})
    print(f"{len(new)} case(s) read from {args.csv}; {len(replaced)} replaced existing id(s)")
    if args.dashas:
        dashas = read_dasha_csv(args.dashas, existing)
        for cid, rows in dashas.items():
            existing[cid] = existing[cid].model_copy(update={"dashas": rows})
        print(f"{sum(map(len, dashas.values()))} dasha row(s) for {len(dashas)} chart(s)")
    if args.dry_run:
        print("dry run: nothing written")
        return 0
    save_cases(list(existing.values()), args.out)
    print(f"wrote {len(existing)} case(s) to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
