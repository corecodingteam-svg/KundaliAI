#!/usr/bin/env python3
"""Convert a hand-filled reference CSV into tests/golden/charts_d1.json.

    uv run python scripts/import_reference_csv.py my_charts.csv
    uv run python scripts/import_reference_csv.py my_charts.csv --dry-run
    uv run python scripts/import_reference_csv.py my_charts.csv --dashas my_dashas.csv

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
Leave all cells of a body blank to skip it (Ketu is optional).

Dasha CSV (tests/golden/dasha_reference_template.csv), one row per period:
  chart_id    id of a chart in the chart CSV or already in charts_d1.json
  level       maha | antar
  maha        Mahadasha lord (Jupiter, Guru, Ju ...)
  antar       Antardasha lord (antar rows only)
  start       YYYY-MM-DD | YYYY-MM-DD HH:MM | YYYY-MM-DD HH:MM:SS
  start_tz    local (default: the chart's time zone / utc_offset) | utc
All dasha rows for a chart replace that chart's previous dasha rows.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.constants import NAKSHATRA_KEYS, SIGN_KEYS  # noqa: E402
from tests.golden.schema import (  # noqa: E402
    BODIES,
    CHARTS_D1,
    ExpectedBody,
    ExpectedDasha,
    GoldenCase,
    GoldenInput,
    load_cases,
    save_cases,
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
DASHA_COLUMNS = ("chart_id", "level", "maha", "antar", "start", "start_tz")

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
    )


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


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("csv", type=Path)
    p.add_argument("--dashas", type=Path, help="dasha reference CSV (long format)")
    p.add_argument("--out", type=Path, default=CHARTS_D1)
    p.add_argument("--self-generated", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--dry-run", action="store_true", help="validate only, do not write")
    args = p.parse_args(argv)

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
