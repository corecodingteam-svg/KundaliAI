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


# ---------------------------------------------------------------- Stage 3 parsers


def test_parse_tithi_variants() -> None:
    from scripts.import_reference_csv import parse_tithi

    assert parse_tithi("Shukla Pratipada") == parse_tithi("sukla padyami") == 1
    assert parse_tithi("Krishna Panchami") == parse_tithi("Krishna 5") == 20
    assert parse_tithi("Purnima") == parse_tithi("Poornima") == 15
    assert parse_tithi("Amavasya") == parse_tithi("30") == 30
    with pytest.raises(RowError, match="paksha"):
        parse_tithi("Panchami")


def test_parse_yoga_and_karana() -> None:
    from scripts.import_reference_csv import parse_karana, parse_yoga

    assert parse_yoga("Vishkambha") == parse_yoga("Vishkumbha") == 1
    assert parse_yoga("Vaidhriti") == parse_yoga("27") == 27
    assert parse_karana("Vishti") == "vishti" and parse_karana("Kinstughna") == "kimstughna"
    with pytest.raises(RowError):
        parse_karana("Bhadra")


def test_parse_local_time_next_day_and_precision() -> None:
    from scripts.import_reference_csv import parse_local_time

    t, prec = parse_local_time("03:10 +1", "2026-11-10", "Asia/Kolkata")
    assert (t.day, t.hour, t.minute, prec) == (11, 3, 10, 60.0)
    t, prec = parse_local_time("2026-11-11 03:10:05", "2026-11-10", "Asia/Kolkata")
    assert (t.day, t.second, prec) == (11, 5, 1.0)
    assert t.utcoffset() is not None


def test_bindus_column() -> None:
    from scripts.import_reference_csv import parse_bindus

    assert parse_bindus("1,2,3,4,5,6,7,8,1,2,3,4") == [1, 2, 3, 4, 5, 6, 7, 8, 1, 2, 3, 4]
    with pytest.raises(RowError, match="12"):
        parse_bindus("1 2 3")


def test_panchang_and_matching_csv_roundtrip(tmp_path: Path) -> None:
    from scripts.import_reference_csv import (
        MATCHING_COLUMNS,
        PANCHANG_COLUMNS,
        read_matching_csv,
        read_panchang_csv,
    )

    prow = {c: "" for c in PANCHANG_COLUMNS}
    prow.update(
        id="p1", date="2026-11-10", lat="26.8467", lng="80.9462", tz="Asia/Kolkata",
        tithi="Shukla Pratipada", tithi_end="14:01", karana="Bava", sunrise="06:22",
    )  # fmt: skip
    pp = tmp_path / "p.csv"
    with pp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=PANCHANG_COLUMNS)
        w.writeheader()
        w.writerow(prow)
    (pc,) = read_panchang_csv(pp)
    assert pc.expected.tithi and pc.expected.tithi.number == 1
    assert pc.expected.karana and pc.expected.karana.key == "bava"
    assert pc.expected.precision_seconds == 60.0

    mrow = {c: "" for c in MATCHING_COLUMNS}
    mrow.update(
        id="m1", bride_date="1992-08-21", bride_time="07:15", bride_lat="19.07", bride_lng="72.88",
        bride_tz="Asia/Kolkata", groom_date="1990-05-15", groom_time="10:30", groom_lat="26.85",
        groom_lng="80.95", groom_tz="Asia/Kolkata", total="9.5", nadi="0", bride_manglik="yes",
    )  # fmt: skip
    mp = tmp_path / "m.csv"
    with mp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MATCHING_COLUMNS)
        w.writeheader()
        w.writerow(mrow)
    (mc,) = read_matching_csv(mp)
    assert mc.expected.total == 9.5 and mc.expected.kootas == {"nadi": 0.0}
    assert mc.expected.bride_manglik is True and mc.expected.groom_manglik is None


def test_stage3_templates_have_only_example_rows() -> None:
    from scripts.import_reference_csv import read_matching_csv, read_panchang_csv

    golden = ROOT / "tests" / "golden"
    assert read_panchang_csv(golden / "panchang_reference_template.csv") == []
    assert read_matching_csv(golden / "matching_reference_template.csv") == []


def test_ashtakavarga_csv_creates_and_merges(tmp_path: Path) -> None:
    from scripts.import_reference_csv import AV_FILE_COLUMNS, read_ashtakavarga_csv
    from tests.golden.schema import GoldenCase, GoldenInput

    row = {c: "" for c in AV_FILE_COLUMNS}
    row.update(
        id="jh-av-01", date="1990-05-15", time="10:30", lat="26.8467", lng="80.9462",
        tz="Asia/Kolkata", sav="30 31 22 23 27 28 30 29 31 27 30 29",
        bav_sun="4 3 5 4 2 6 3 5 4 4 5 3",
    )  # fmt: skip
    path = tmp_path / "av.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=AV_FILE_COLUMNS)
        w.writeheader()
        w.writerow(row)
    (new,) = read_ashtakavarga_csv(path, {})
    assert new.expected == {} and new.ashtakavarga["sav"][0] == 30
    assert set(new.ashtakavarga) == {"sav", "sun"}
    existing = GoldenCase(
        id="jh-av-01",
        source="x",
        input=GoldenInput(date="1990-05-15", time="10:30", tz="UTC", lat=0, lng=0),
        expected={},
        notes="keep me",
    )
    (merged,) = read_ashtakavarga_csv(path, {"jh-av-01": existing})
    assert merged.notes == "keep me" and merged.ashtakavarga["sun"][0] == 4
    assert (
        read_ashtakavarga_csv(ROOT / "tests" / "golden" / "ashtakavarga_reference_template.csv", {})
        == []
    )
