#!/usr/bin/env python3
"""Generate SELF-GENERATED sample golden charts from raw Swiss Ephemeris calls.

    uv run python scripts/generate_sample_golden.py

Writes tests/golden/sample_self_generated.csv and
sample_self_generated_dashas.csv (same formats as the reference templates),
imports them into charts_d1.json with ``self_generated: true``, then adds the
signs for all 16 vargas.

This deliberately does NOT use ``engine/``: UTC, Julian Day, longitudes,
Lagna, nakshatra, pada, varga signs and dasha dates are re-derived here with
separately written formulas (e.g. Navamsa as a continuous 108-part count,
dashas with float day arithmetic). The golden tests therefore cross-check the
engine's code paths. It is **not** independent verification of astronomical
or astrological correctness: both sides use Swiss Ephemeris and the same
reading of BPHS. Add hand-copied references from Jagannatha Hora, Drik
Panchang or AstroSage via scripts/import_reference_csv.py.
"""

from __future__ import annotations

import csv
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import swisseph as swe

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.import_reference_csv import (  # noqa: E402
    COLUMNS,
    DASHA_COLUMNS,
    PANCHANG_COLUMNS,
)
from scripts.import_reference_csv import main as import_main  # noqa: E402
from tests.golden.schema import load_cases, save_cases  # noqa: E402

GOLDEN = ROOT / "tests" / "golden"
OUT_CSV = GOLDEN / "sample_self_generated.csv"
OUT_DASHA_CSV = GOLDEN / "sample_self_generated_dashas.csv"
OUT_PANCHANG_CSV = GOLDEN / "sample_self_generated_panchang.csv"
SOURCE = "SELF-GENERATED: raw pyswisseph 2.10.03 (not independent verification)"

MODES = {
    "lahiri": swe.SIDM_LAHIRI,
    "raman": swe.SIDM_RAMAN,
    "kp": swe.SIDM_KRISHNAMURTI,
    "true_chitra": swe.SIDM_TRUE_CITRA,
}
PLANETS = {
    "sun": swe.SUN,
    "moon": swe.MOON,
    "mars": swe.MARS,
    "mercury": swe.MERCURY,
    "jupiter": swe.JUPITER,
    "venus": swe.VENUS,
    "saturn": swe.SATURN,
}

# id, name, date, time, place, lat, lng, tz, ayanamsa, node_type
CASES = (
    ("self-01-lucknow", "Sample A", "1990-05-15", "10:30", "Lucknow", 26.8467, 80.9462, "Asia/Kolkata", "lahiri", "mean"),
    ("self-02-mumbai", "Sample B", "1975-11-03", "23:45", "Mumbai", 19.0728, 72.8826, "Asia/Kolkata", "true_chitra", "true"),
    ("self-03-chennai", "Sample C", "2001-01-26", "05:15", "Chennai", 13.0878, 80.2785, "Asia/Kolkata", "raman", "mean"),
    ("self-04-kolkata-1942", "Sample D (war time +06:30)", "1942-10-15", "06:00", "Kolkata", 22.5626, 88.3630, "Asia/Kolkata", "lahiri", "mean"),
    ("self-05-new-york-dst", "Sample E (EDT)", "1985-07-04", "14:20", "New York", 40.7143, -74.0060, "America/New_York", "kp", "mean"),
)  # fmt: skip

# ---------------------------------------------------------------- vargas
# 0-based signs. Written as "first sign of the count" per sign, the way
# textbooks tabulate them, rather than the engine's modality/parity helpers.
ODD = (True, False) * 6
START = {
    4: lambda s: s,
    7: lambda s: s if ODD[s] else s + 6,
    10: lambda s: s if ODD[s] else s + 8,
    12: lambda s: s,
    16: lambda s: [0, 4, 8][s % 3],
    20: lambda s: [0, 8, 4][s % 3],
    24: lambda s: 4 if ODD[s] else 3,
    27: lambda s: [0, 3, 6, 9][s % 4],
    40: lambda s: 0 if ODD[s] else 6,
    45: lambda s: [0, 4, 8][s % 3],
    60: lambda s: s,
}
STEP = {4: 3}  # chaturthamsa jumps by kendras
D30_ODD = [(5, 0), (10, 10), (18, 8), (25, 2), (30, 6)]
D30_EVEN = [(5, 1), (12, 5), (20, 11), (25, 9), (30, 7)]


def varga_signs(lon: float) -> dict[int, int]:
    """1-based sign for each of the 16 divisions."""
    s, d = int(lon // 30), lon % 30
    out = {1: s, 9: int(lon * 108 // 360) % 12}
    out[2] = (4 if d < 15 else 3) if ODD[s] else (3 if d < 15 else 4)
    out[3] = (s + [0, 4, 8][min(int(d * 3 // 30), 2)]) % 12
    for n, start in START.items():
        part = min(int(d * n // 30), n - 1)
        out[n] = (start(s) + part * STEP.get(n, 1)) % 12
    out[30] = next(sign for limit, sign in (D30_ODD if ODD[s] else D30_EVEN) if d < limit)
    return {n: v + 1 for n, v in sorted(out.items())}


# ---------------------------------------------------------------- dashas
VIM = [
    ("ketu", 7),
    ("venus", 20),
    ("sun", 6),
    ("moon", 10),
    ("mars", 7),
    ("rahu", 18),
    ("jupiter", 16),
    ("saturn", 19),
    ("mercury", 17),
]
YEAR = timedelta(days=365.25)


def dasha_rows(cid: str, moon: float, birth: datetime) -> list[dict[str, str]]:
    """9 Maha starts + all Antar starts of the first two Mahas, in UTC."""
    span = 360 / 27
    nak = int(moon // span)
    frac = (moon - nak * span) / span
    first = nak % 9
    start = birth - VIM[first][1] * frac * YEAR
    rows: list[dict[str, Any]] = []
    for k in range(9):
        lord, years = VIM[(first + k) % 9]
        rows.append({"level": "maha", "maha": lord, "antar": "", "start": start})
        if k < 2:
            sub = start
            for j in range(9):
                alord, ayears = VIM[(first + k + j) % 9]
                rows.append({"level": "antar", "maha": lord, "antar": alord, "start": sub})
                sub += years * ayears / 120 * YEAR
        start += years * YEAR
    return [
        {
            "chart_id": cid,
            "level": r["level"],
            "maha": r["maha"],
            "antar": r["antar"],
            "start": r["start"].strftime("%Y-%m-%d %H:%M:%S"),
            "start_tz": "utc",
        }
        for r in rows
    ]


# ---------------------------------------------------------------- D1


def dms(deg_in_sign: float) -> str:
    """Degrees within sign as D°M'S.ss" (rounded to 0.01")."""
    total = round(deg_in_sign * 360000)
    d, rem = divmod(total, 360000)
    m, cs = divmod(rem, 6000)
    return f"{d}°{m:02d}'{cs / 100:05.2f}\""


def describe(lon: float) -> tuple[str, str, str, str]:
    """sign, dms, nakshatra, pada via integer arc-second arithmetic."""
    arcsec = lon * 3600.0
    sign = int(arcsec // 108000) + 1
    nak = int(arcsec // 48000) + 1
    pada = int((arcsec - (nak - 1) * 48000) // 12000) + 1
    return str(sign), dms(lon - (sign - 1) * 30), str(nak), str(pada)


def compute(
    case: tuple[object, ...],
) -> tuple[dict[str, str], list[dict[str, str]], dict[str, float]]:
    """Chart row, dasha rows and raw longitudes for one case."""
    cid, name, d, t, place, lat, lng, tz, ayan, node = case
    assert isinstance(lat, float) and isinstance(lng, float)  # noqa: S101
    local = datetime.fromisoformat(f"{d}T{t}").replace(tzinfo=ZoneInfo(str(tz)))
    utc = local.astimezone(UTC)
    _et, jd = swe.utc_to_jd(
        utc.year, utc.month, utc.day, utc.hour, utc.minute, float(utc.second), 1
    )
    swe.set_sid_mode(MODES[str(ayan)], 0, 0)
    flags = swe.FLG_SWIEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL

    row = {c: "" for c in COLUMNS}
    row.update(
        id=str(cid),
        name=str(name),
        date=str(d),
        time=str(t),
        place=str(place),
        lat=str(lat),
        lng=str(lng),
        tz=str(tz),
        ayanamsa=str(ayan),
        node_type=str(node),
        source=SOURCE,
        notes=f"UTC {utc.isoformat()}",
        dasha_year_days="365.25",
    )
    lons: dict[str, float] = {}
    _cusps, ascmc = swe.houses_ex(jd, lat, lng, b"W", swe.FLG_SIDEREAL)
    lons["lagna"] = ascmc[0]
    for body, pid in PLANETS.items():
        lons[body] = swe.calc_ut(jd, pid, flags)[0][0]
    rahu = swe.calc_ut(jd, swe.MEAN_NODE if node == "mean" else swe.TRUE_NODE, flags)[0][0]
    lons["rahu"], lons["ketu"] = rahu, (rahu + 180.0) % 360.0

    for body, lon in lons.items():
        for field, value in zip(("sign", "dms", "nakshatra", "pada"), describe(lon), strict=True):
            row[f"{body}_{field}"] = value
        signs = varga_signs(lon)
        row[f"{body}_d9_sign"], row[f"{body}_d10_sign"] = str(signs[9]), str(signs[10])
    return row, dasha_rows(str(cid), lons["moon"], utc), lons


# ---------------------------------------------------------------- panchang
# Independent of engine/panchang.py: elements are found by scanning in 15-minute
# steps and bisecting (the engine uses Newton iteration), and names are written
# as people type them so the importer's parsers are exercised too.

PANCHANG_CASES = (
    ("self-p01-lucknow", "2026-11-10", "Lucknow", 26.8467, 80.9462, "Asia/Kolkata"),
    ("self-p02-mumbai", "2026-03-19", "Mumbai", 19.0728, 72.8826, "Asia/Kolkata"),
    ("self-p03-chennai", "2025-01-14", "Chennai", 13.0878, 80.2785, "Asia/Kolkata"),
    ("self-p04-kolkata-1942", "1942-10-15", "Kolkata", 22.5626, 88.3630, "Asia/Kolkata"),
    ("self-p05-delhi", "2000-01-01", "New Delhi", 28.6139, 77.2090, "Asia/Kolkata"),
    ("self-p06-new-york", "2026-07-04", "New York", 40.7143, -74.0060, "America/New_York"),
)
TITHI_NAMES = [
    "Pratipada",
    "Dwitiya",
    "Tritiya",
    "Chaturthi",
    "Panchami",
    "Shashthi",
    "Saptami",
    "Ashtami",
    "Navami",
    "Dashami",
    "Ekadashi",
    "Dwadashi",
    "Trayodashi",
    "Chaturdashi",
]
NAK_NAMES = [
    "Ashwini",
    "Bharani",
    "Krittika",
    "Rohini",
    "Mrigashira",
    "Ardra",
    "Punarvasu",
    "Pushya",
    "Ashlesha",
    "Magha",
    "Purva-Phalguni",
    "Uttara-Phalguni",
    "Hasta",
    "Chitra",
    "Swati",
    "Vishakha",
    "Anuradha",
    "Jyeshtha",
    "Mula",
    "Purva-Ashadha",
    "Uttara-Ashadha",
    "Shravana",
    "Dhanishta",
    "Shatabhisha",
    "Purva-Bhadrapada",
    "Uttara-Bhadrapada",
    "Revati",
]
YOGA_NAMES = [
    "Vishkambha",
    "Priti",
    "Ayushman",
    "Saubhagya",
    "Shobhana",
    "Atiganda",
    "Sukarma",
    "Dhriti",
    "Shula",
    "Ganda",
    "Vriddhi",
    "Dhruva",
    "Vyaghata",
    "Harshana",
    "Vajra",
    "Siddhi",
    "Vyatipata",
    "Variyana",
    "Parigha",
    "Shiva",
    "Siddha",
    "Sadhya",
    "Shubha",
    "Shukla",
    "Brahma",
    "Indra",
    "Vaidhriti",
]
MOVABLE = ["Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti"]
RAHU_PART_BY_WEEKDAY = {0: 2, 1: 7, 2: 5, 3: 6, 4: 4, 5: 3, 6: 8}  # Python weekday() -> part


def _tithi_name(n: int) -> str:
    if n == 15:
        return "Purnima"
    if n == 30:
        return "Amavasya"
    return ("Shukla " if n < 15 else "Krishna ") + TITHI_NAMES[(n - 1) % 15]


def _karana_name(n: int) -> str:
    if n == 1:
        return "Kimstughna"
    if n <= 57:
        return MOVABLE[(n - 2) % 7]
    return ("Shakuni", "Chatushpada", "Naga")[n - 58]


def _sid(jd: float, body: int) -> float:
    return float(swe.calc_ut(jd, body, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)[0][0])


def _index(jd: float, kind: str) -> int:
    sun, moon = _sid(jd, swe.SUN), _sid(jd, swe.MOON)
    if kind == "tithi":
        return int(((moon - sun) % 360) // 12)
    if kind == "karana":
        return int(((moon - sun) % 360) // 6)
    if kind == "nakshatra":
        return int(moon // (360 / 27))
    return int(((moon + sun) % 360) // (360 / 27))  # yoga


def _end(jd: float, kind: str) -> float:
    start = _index(jd, kind)
    t = jd
    while _index(t + 1 / 96, kind) == start:
        t += 1 / 96
    lo, hi = t, t + 1 / 96
    while hi - lo > 1e-7:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _index(mid, kind) == start else (lo, mid)
    return hi


def _local(jd: float, tz: ZoneInfo) -> str:
    y, mo, d, h, mi, sec = swe.jdut1_to_utc(jd, 1)
    dt = datetime(int(y), int(mo), int(d), int(h), int(mi), tzinfo=UTC) + timedelta(
        seconds=float(sec)
    )
    return dt.astimezone(tz).strftime("%Y-%m-%d %H:%M:%S")


def panchang_row(case: tuple[object, ...]) -> dict[str, str]:
    """One panchang CSV row from raw swisseph calls."""
    cid, day, city, lat, lng, tz_name = case
    assert isinstance(lat, float) and isinstance(lng, float)  # noqa: S101
    tz = ZoneInfo(str(tz_name))
    midnight = datetime.fromisoformat(f"{day}T00:00").replace(tzinfo=tz).astimezone(UTC)
    _et, jd0 = swe.utc_to_jd(
        midnight.year, midnight.month, midnight.day, midnight.hour, midnight.minute, 0.0, 1
    )
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    geo = (lng, lat, 0.0)
    sunrise = swe.rise_trans(jd0, swe.SUN, swe.CALC_RISE, geo, 1013.25, 15.0)[1][0]
    sunset = swe.rise_trans(sunrise, swe.SUN, swe.CALC_SET, geo, 1013.25, 15.0)[1][0]
    part = (sunset - sunrise) / 8
    k = RAHU_PART_BY_WEEKDAY[datetime.fromisoformat(str(day)).weekday()]
    row = {c: "" for c in PANCHANG_COLUMNS}
    row.update(
        id=str(cid),
        date=str(day),
        city=str(city),
        lat=str(lat),
        lng=str(lng),
        tz=str(tz_name),
        ayanamsa="lahiri",
        sunrise_definition="upper_limb",
        source=SOURCE,
        sunrise=_local(sunrise, tz),
        sunset=_local(sunset, tz),
        tithi=_tithi_name(_index(sunrise, "tithi") + 1),
        tithi_end=_local(_end(sunrise, "tithi"), tz),
        nakshatra=NAK_NAMES[_index(sunrise, "nakshatra")],
        nakshatra_end=_local(_end(sunrise, "nakshatra"), tz),
        yoga=YOGA_NAMES[_index(sunrise, "yoga")],
        yoga_end=_local(_end(sunrise, "yoga"), tz),
        karana=_karana_name(_index(sunrise, "karana") + 1),
        karana_end=_local(_end(sunrise, "karana"), tz),
        rahu_kaal_start=_local(sunrise + (k - 1) * part, tz),
        rahu_kaal_end=_local(sunrise + k * part, tz),
    )
    return row


def main() -> int:
    """Generate the CSVs, import them, then add all-varga signs."""
    swe.set_ephe_path(str(ROOT / "data" / "ephe"))
    results = [compute(c) for c in CASES]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(r[0] for r in results)
    with OUT_DASHA_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=DASHA_COLUMNS)
        w.writeheader()
        for r in results:
            w.writerows(r[1])
    print(f"wrote {OUT_CSV.name} and {OUT_DASHA_CSV.name}")
    with OUT_PANCHANG_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=PANCHANG_COLUMNS)
        w.writeheader()
        w.writerows(panchang_row(c) for c in PANCHANG_CASES)
    print(f"wrote {OUT_PANCHANG_CSV.name}")
    rc = import_main(
        [
            str(OUT_CSV),
            "--dashas",
            str(OUT_DASHA_CSV),
            "--panchang",
            str(OUT_PANCHANG_CSV),
            "--self-generated",
        ]
    )
    if rc:
        return rc

    lons_by_id = {str(c[0]): r[2] for c, r in zip(CASES, results, strict=True)}
    cases = load_cases()
    for i, case in enumerate(cases):
        if case.id not in lons_by_id:
            continue
        expected = {
            body: exp.model_copy(update={"vargas": varga_signs(lons_by_id[case.id][body])})
            for body, exp in case.expected.items()
        }
        cases[i] = case.model_copy(update={"expected": expected})
    save_cases(cases)
    print("added all-varga signs to self-generated cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
