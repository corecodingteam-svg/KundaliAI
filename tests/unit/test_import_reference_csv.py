"""Reference CSV importer: parsing of hand-entered values."""

import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.import_reference_csv import (  # noqa: E402
    COLUMNS,
    NAKSHATRA_ALIASES,
    SIGN_ALIASES,
    RowError,
    parse_coord,
    parse_dms,
    parse_nakshatra,
    parse_sign,
    read_csv,
)

TEMPLATE = ROOT / "tests" / "golden" / "reference_template.csv"


def test_template_header_matches_importer() -> None:
    with TEMPLATE.open(encoding="utf-8") as f:
        assert tuple(next(csv.reader(f))) == COLUMNS


def test_template_example_row_is_ignored() -> None:
    assert read_csv(TEMPLATE) == []


@pytest.mark.parametrize(
    ("text", "deg", "prec"),
    [
        ("15°23'45\"", 15 + 23 / 60 + 45 / 3600, 1.0),
        ("15:23:45.5", 15 + 23 / 60 + 45.5 / 3600, 0.1),
        ("15 23", 15 + 23 / 60, 60.0),
        ("15d23m45s R", 15 + 23 / 60 + 45 / 3600, 1.0),
        ("0°00'00\"", 0.0, 1.0),
    ],
)
def test_parse_dms(text: str, deg: float, prec: float) -> None:
    got, got_prec = parse_dms(text)
    assert got == pytest.approx(deg) and got_prec == pytest.approx(prec)


@pytest.mark.parametrize("bad", ["45°10'00\"", "15:61:00", "abc", ""])
def test_parse_dms_rejects(bad: str) -> None:
    with pytest.raises(RowError):
        parse_dms(bad)


def test_sign_and_nakshatra_names() -> None:
    assert parse_sign("Aries") == parse_sign("mesha") == parse_sign("1") == 1
    assert parse_sign("Vrishchika") == parse_sign("Scorpio") == 8
    assert parse_nakshatra("Ashwini") == parse_nakshatra("Aswini") == 1
    assert parse_nakshatra("Poorva Phalguni") == parse_nakshatra("Purva Phalguni") == 11
    assert parse_nakshatra("Jyeshta") == parse_nakshatra("Jyeshtha") == 18
    assert parse_nakshatra("Shatabhisha") == parse_nakshatra("Satabhisha") == 24
    assert parse_nakshatra("27") == 27
    with pytest.raises(RowError):
        parse_nakshatra("Uttara")  # ambiguous: three Uttara nakshatras


def test_alias_tables_have_no_conflicts() -> None:
    # Building the dicts would silently overwrite; recompute and compare counts.
    assert len(set(SIGN_ALIASES.values())) == 12
    assert len(set(NAKSHATRA_ALIASES.values())) == 27


def test_parse_coord() -> None:
    assert parse_coord("26.8467", "N", "S") == pytest.approx(26.8467)
    assert parse_coord("26°51'N", "N", "S") == pytest.approx(26.85)
    assert parse_coord("74 0 36 W", "E", "W") == pytest.approx(-74.01)
    assert parse_coord("-74.006", "E", "W") == pytest.approx(-74.006)


def test_roundtrip_row(tmp_path: Path) -> None:
    row = {c: "" for c in COLUMNS}
    row.update(
        id="t1",
        date="1990-05-15",
        time="10:30",
        lat="26.8467",
        lng="80.9462",
        tz="Asia/Kolkata",
        source="unit test",
        moon_sign="Sagittarius",
        moon_dms="29°50'32\"",
        moon_nakshatra="Uttarashadha",
        moon_pada="1",
    )
    path = tmp_path / "r.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerow(row)
    (case,) = read_csv(path)
    moon = case.expected["moon"]
    assert moon.sign == 9 and moon.nakshatra == 21 and moon.pada == 1
    assert moon.longitude == pytest.approx(240 + 29 + 50 / 60 + 32 / 3600)
    assert not case.self_generated and case.input.ayanamsa == "lahiri"


def test_errors_are_reported_with_line_numbers(tmp_path: Path) -> None:
    row = {c: "" for c in COLUMNS}
    row.update(id="bad", date="1990-05-15", time="10:30", lat="1", lng="1", tz="UTC")
    row.update(sun_sign="Aries", sun_dms="45°00'00\"")
    path = tmp_path / "r.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerow(row)
    with pytest.raises(SystemExit, match="line 2"):
        read_csv(path)


def test_dasha_year_days_imported_and_used(tmp_path: Path) -> None:
    """Owner decision (ADR 0003): each golden dasha comparison uses the
    reference software's own year length from the dasha_year_days column."""
    from datetime import UTC, datetime

    from engine.dasha.vimshottari import vimshottari_from_moon
    from engine.models import DashaSettings

    row = {c: "" for c in COLUMNS}
    row.update(
        id="y360",
        date="1990-05-15",
        time="10:30",
        lat="26.8467",
        lng="80.9462",
        tz="Asia/Kolkata",
        source="unit test",
        dasha_year_days="360",
        moon_sign="Aries",
        moon_dms="0°00'00\"",
    )
    path = tmp_path / "r.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerow(row)
    (case,) = read_csv(path)
    assert case.dasha_year_days == 360.0
    birth = datetime(1990, 1, 1, tzinfo=UTC)
    d = vimshottari_from_moon(0.0, birth, DashaSettings(year_days=case.dasha_year_days))
    assert (d.periods[0].end - d.periods[0].start).days == 7 * 360
