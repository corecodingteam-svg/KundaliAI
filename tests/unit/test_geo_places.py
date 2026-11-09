"""Place search against the committed fixture (regenerate: scripts/make_place_fixture.py)."""

from pathlib import Path

import pytest

from engine.geo import DEFAULT_INDEX_PATH, PlaceIndex, normalize_name, search_places

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "places_sample.jsonl.gz"


@pytest.fixture(scope="module")
def idx() -> PlaceIndex:
    return PlaceIndex(FIXTURE)


def test_lucknow_top_hit(idx: PlaceIndex) -> None:
    r = idx.search("Lucknow")[0]
    assert (r.name, r.admin1, r.country, r.country_code) == (
        "Lucknow",
        "Uttar Pradesh",
        "India",
        "IN",
    )
    assert r.timezone == "Asia/Kolkata"
    assert r.latitude == pytest.approx(26.85, abs=0.05)
    assert r.longitude == pytest.approx(80.92, abs=0.05)


def test_hindi_query_and_display(idx: PlaceIndex) -> None:
    r = idx.search("लखनऊ", lang="hi")[0]
    assert (r.name, r.admin1, r.country) == ("लखनऊ", "उत्तर प्रदेश", "भारत")


def test_english_query_hindi_display(idx: PlaceIndex) -> None:
    assert idx.search("Mumbai", lang="hi")[0].name == "मुंबई"


def test_historic_name_finds_modern_city(idx: PlaceIndex) -> None:
    r = idx.search("Bombay")[0]
    assert r.name == "Mumbai" and r.matched_name == "Bombay"
    assert idx.search("Calcutta")[0].name == "Kolkata"


def test_kathmandu_timezone(idx: PlaceIndex) -> None:
    assert idx.search("Kathmandu")[0].timezone == "Asia/Kathmandu"


def test_new_york(idx: PlaceIndex) -> None:
    r = idx.search("New York")[0]
    assert r.name == "New York City" and r.timezone == "America/New_York"


def test_exact_match_ranks_before_prefix_and_word_match(idx: PlaceIndex) -> None:
    names = [r.name for r in idx.search("York", limit=20)]
    assert names[0] == "York"
    assert names.index("York") < names.index("New York City")


def test_prefix_ranked_by_population(idx: PlaceIndex) -> None:
    assert idx.search("luck")[0].name == "Lucknow"
    pops = [r.population for r in idx.search("Mumb", limit=5)]
    assert pops == sorted(pops, reverse=True)


def test_region_qualifier(idx: PlaceIndex) -> None:
    results = idx.search("Lucknow, Victoria")
    assert results and all(r.country_code == "AU" for r in results)


def test_unknown_language_falls_back_to_english(idx: PlaceIndex) -> None:
    assert idx.search("Chennai", lang="ta")[0].name == "Chennai"


def test_limit_and_empty(idx: PlaceIndex) -> None:
    assert len(idx.search("a", limit=3)) <= 3
    assert idx.search("   ") == []
    assert idx.search("Lucknow", limit=0) == []


def test_normalize_name() -> None:
    assert normalize_name("  São   Paulo ") == "sao paulo"
    assert normalize_name("Navi-Mumbai") == "navi mumbai"
    # Devanagari vowel signs are combining marks and must survive.
    assert normalize_name("लखनऊ") == "लखनऊ"
    assert normalize_name("मुंबई") == "मुंबई"


@pytest.mark.skipif(not DEFAULT_INDEX_PATH.exists(), reason="full place index not built")
def test_full_index_search() -> None:
    results = search_places("वाराणसी", lang="hi", limit=3)
    assert results and results[0].country == "भारत"
    assert search_places("Varanasi")[0].admin1 == "Uttar Pradesh"


def test_region_codes(idx: PlaceIndex) -> None:
    assert idx.search("Lucknow")[0].region == "IN.36"
    assert idx.search("Mumbai")[0].region == "IN.16"


def test_nearest_region(idx: PlaceIndex) -> None:
    assert idx.nearest_region(26.85, 80.95) == "IN.36"  # Lucknow
    assert idx.nearest_region(0.0, -30.0) is None  # mid-Atlantic
