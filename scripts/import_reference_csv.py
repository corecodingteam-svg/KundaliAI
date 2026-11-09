#!/usr/bin/env python3
"""Convert a hand-filled reference CSV into tests/golden/charts_d1.json.

    uv run python scripts/import_reference_csv.py my_charts.csv
    uv run python scripts/import_reference_csv.py my_charts.csv --dry-run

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
Leave all four cells of a body blank to skip it (Ketu is optional).
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.constants import NAKSHATRA_KEYS, SIGN_KEYS  # noqa: E402
from tests.golden.schema import (  # noqa: E402
    BODIES,
    CHARTS_D1,
    ExpectedBody,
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
BODY_FIELDS = ("sign", "dms", "nakshatra", "pada")
COLUMNS = BASE_COLUMNS + tuple(f"{b}_{f}" for b in BODIES for f in BODY_FIELDS)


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
        if not any(cells):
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
    )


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
    p.add_argument("--out", type=Path, default=CHARTS_D1)
    p.add_argument("--self-generated", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--dry-run", action="store_true", help="validate only, do not write")
    args = p.parse_args(argv)

    new = read_csv(args.csv, self_generated=args.self_generated)
    existing = {c.id: c for c in load_cases(args.out)}
    replaced = [c.id for c in new if c.id in existing]
    existing.update({c.id: c for c in new})
    print(f"{len(new)} case(s) read from {args.csv}; {len(replaced)} replaced existing id(s)")
    if args.dry_run:
        print("dry run: nothing written")
        return 0
    save_cases(list(existing.values()), args.out)
    print(f"wrote {len(existing)} case(s) to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
