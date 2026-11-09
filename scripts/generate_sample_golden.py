#!/usr/bin/env python3
"""Generate SELF-GENERATED sample golden charts from raw Swiss Ephemeris calls.

    uv run python scripts/generate_sample_golden.py

Writes tests/golden/sample_self_generated.csv (same format as
reference_template.csv) and imports it into charts_d1.json with
``self_generated: true``.

This deliberately does NOT use ``engine/``: it re-derives UTC, Julian Day,
sidereal longitudes, Lagna, nakshatra and pada with the simplest possible
direct calls, so the golden tests check the engine's wrapper logic (time
zones, flags, node/Ketu handling, sign/nakshatra arithmetic). It is **not**
independent verification of astronomical accuracy: both sides use the same
Swiss Ephemeris. Replace/augment with hand-copied references from Jagannatha
Hora, Drik Panchang or AstroSage via scripts/import_reference_csv.py.
"""

from __future__ import annotations

import csv
import sys
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import swisseph as swe

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.import_reference_csv import COLUMNS  # noqa: E402
from scripts.import_reference_csv import main as import_main  # noqa: E402

OUT_CSV = ROOT / "tests" / "golden" / "sample_self_generated.csv"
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


def dms(deg_in_sign: float) -> str:
    """Degrees within sign as D°M'S.ss" (rounded to 0.01")."""
    total = round(deg_in_sign * 360000)  # hundredths of an arc-second
    d, rem = divmod(total, 360000)
    m, cs = divmod(rem, 6000)
    return f"{d}°{m:02d}'{cs / 100:05.2f}\""


def describe(lon: float) -> tuple[str, str, str, str]:
    """sign, dms, nakshatra, pada computed with integer arc-second arithmetic."""
    arcsec = lon * 3600.0
    sign = int(arcsec // 108000) + 1  # 30° = 108000"
    nak_size = 48000  # 13°20' = 48000"
    nak = int(arcsec // nak_size) + 1
    pada = int((arcsec - (nak - 1) * nak_size) // (nak_size / 4)) + 1
    return str(sign), dms(lon - (sign - 1) * 30), str(nak), str(pada)


def compute(case: tuple[object, ...]) -> dict[str, str]:
    """One CSV row from raw swisseph calls."""
    cid, name, d, t, place, lat, lng, tz, ayan, node = case
    assert isinstance(lat, float) and isinstance(lng, float)  # noqa: S101
    local = datetime.fromisoformat(f"{d}T{t}").replace(tzinfo=ZoneInfo(str(tz)))
    utc = local.astimezone(UTC)
    _et, jd = swe.utc_to_jd(
        utc.year, utc.month, utc.day, utc.hour, utc.minute, float(utc.second), 1
    )
    swe.set_sid_mode(MODES[str(ayan)], 0, 0)
    flags = swe.FLG_SWIEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL

    row = {
        "id": str(cid),
        "name": str(name),
        "date": str(d),
        "time": str(t),
        "place": str(place),
        "lat": str(lat),
        "lng": str(lng),
        "tz": str(tz),
        "utc_offset": "",
        "ayanamsa": str(ayan),
        "node_type": str(node),
        "source": SOURCE,
        "notes": f"UTC {utc.isoformat()}",
    }

    def put(body: str, lon: float) -> None:
        for field, value in zip(("sign", "dms", "nakshatra", "pada"), describe(lon), strict=True):
            row[f"{body}_{field}"] = value

    _cusps, ascmc = swe.houses_ex(jd, lat, lng, b"W", swe.FLG_SIDEREAL)
    put("lagna", ascmc[0])
    for body, pid in PLANETS.items():
        xx, _ = swe.calc_ut(jd, pid, flags)
        put(body, xx[0])
    xx, _ = swe.calc_ut(jd, swe.MEAN_NODE if node == "mean" else swe.TRUE_NODE, flags)
    put("rahu", xx[0])
    put("ketu", (xx[0] + 180.0) % 360.0)
    return row


def main() -> int:
    """Generate the CSV and import it."""
    swe.set_ephe_path(str(ROOT / "data" / "ephe"))
    rows = [compute(c) for c in CASES]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT_CSV}")
    return import_main([str(OUT_CSV), "--self-generated"])


if __name__ == "__main__":
    sys.exit(main())
