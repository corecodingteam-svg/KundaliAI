"""Live endpoints: health, version, place search, chart preview; error format."""

from functools import partial
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.routers import places
from api.settings import Settings
from engine import __version__ as engine_version
from engine.geo import PlaceIndex, search_places
from rules.findings import default_library
from tests.settings_patch import use_settings

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "places_sample.jsonl.gz"
TESTER = {"X-Dev-Role": "tester"}
META_KEYS = {
    "engine_version",
    "ruleset_version",
    "template_version",
    "model_version",
    "language",
    "generated_at",
}
LUCKNOW_BODY: dict[str, Any] = {
    "birth": {
        "date": "1990-05-15",
        "time": "10:30:00",
        "place": {
            "name": "Lucknow",
            "latitude": 26.8467,
            "longitude": 80.9462,
            "timezone": "Asia/Kolkata",
        },
    },
    "at": "2026-11-10T06:00:00Z",
}

client = TestClient(app)
USER = {"X-Dev-User": "api-live-tests"}


@pytest.fixture(autouse=True)
def fixture_place_index(monkeypatch: pytest.MonkeyPatch) -> None:
    idx = PlaceIndex(FIXTURE)
    monkeypatch.setattr(places, "engine_search", partial(search_places, index=idx))


def test_health_envelope() -> None:
    body = client.get("/v1/health").json()
    assert body["data"] == {"status": "ok"}
    assert set(body["meta"]) == META_KEYS
    assert body["meta"]["engine_version"] == engine_version


def test_version() -> None:
    assert client.get("/v1/version").json()["data"]["engine_version"] == engine_version


def test_places_search_english_and_hindi() -> None:
    en = client.get("/v1/places/search", params={"q": "Lucknow"}, headers=USER).json()
    assert en["data"]["items"][0]["name"] == "Lucknow"
    assert en["meta"]["language"] == "en"
    hi = client.get(
        "/v1/places/search",
        params={"q": "लखनऊ"},
        headers={**USER, "Accept-Language": "hi-IN,hi;q=0.9"},
    ).json()
    top = hi["data"]["items"][0]
    assert (top["name"], top["admin1"], top["country"]) == ("लखनऊ", "उत्तर प्रदेश", "भारत")
    assert hi["meta"]["language"] == "hi"
    # Explicit ?lang= wins over Accept-Language.
    r = client.get("/v1/places/search", params={"q": "Mumbai", "lang": "hi"}, headers=USER)
    assert r.json()["data"]["items"][0]["name"] == "मुंबई"


def test_places_validation_problem_is_localised() -> None:
    r = client.get("/v1/places/search", params={"q": ""}, headers={**USER, "Accept-Language": "hi"})
    assert r.status_code == 422
    assert r.headers["content-type"].startswith("application/problem+json")
    p = r.json()
    assert p["code"] == "validation_error" and p["status"] == 422
    assert p["title"] == "कुछ जानकारी अधूरी या ग़लत है"
    assert p["errors"][0]["loc"] == "query.q"


def test_places_index_missing_is_503(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(*_a: Any, **_k: Any) -> Any:
        raise FileNotFoundError

    monkeypatch.setattr(places, "engine_search", missing)
    r = client.get("/v1/places/search", params={"q": "x"}, headers=USER)
    assert r.status_code == 503 and r.json()["code"] == "place_index_unavailable"


def test_preview_lucknow() -> None:
    r = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers=TESTER)
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert data["chart"]["lagna"]["sign"] == 4  # Cancer
    assert data["chart"]["engine_version"] == engine_version
    assert [v["division"] for v in data["vargas"]] == [
        1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60,
    ]  # fmt: skip
    vim = data["dasha"]["vimshottari_current"]["periods"]
    assert [p["level"] for p in vim] == [1, 2, 3, 4, 5]
    assert vim[0]["name"] == "rahu"
    assert [p["level"] for p in data["dasha"]["yogini_current"]["periods"]] == [1, 2]
    assert data["dasha"]["vimshottari_mahadashas"][0]["name"] == "sun"
    assert set(data["vargottama"]) == {"moon", "saturn"}


def test_preview_is_deterministic_for_same_input() -> None:
    a = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers=TESTER).json()["data"]
    b = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers=TESTER).json()["data"]
    assert a == b


def test_preview_unknown_time_uses_noon() -> None:
    body = {**LUCKNOW_BODY, "birth": {**LUCKNOW_BODY["birth"], "time": None}}
    data = client.post("/v1/charts/preview", json=body, headers=TESTER).json()["data"]
    assert data["chart"]["birth"]["local_time"] == "12:00:00"
    assert data["chart"]["birth"]["accuracy"] == "unknown"


def test_preview_requires_tester_role() -> None:
    assert client.post("/v1/charts/preview", json=LUCKNOW_BODY).status_code == 401
    r = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers={"X-Dev-Role": "user"})
    assert r.status_code == 403 and r.json()["code"] == "forbidden"
    assert (
        client.post(
            "/v1/charts/preview", json=LUCKNOW_BODY, headers={"X-Dev-Role": "admin"}
        ).status_code
        == 200
    )


def test_preview_dev_headers_only_in_dev(monkeypatch: pytest.MonkeyPatch) -> None:
    use_settings(monkeypatch, Settings(env="staging"))
    r = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers=TESTER)
    assert r.status_code == 401
    use_settings(monkeypatch, Settings(env="prod"))
    r = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers=TESTER)
    assert r.status_code == 404  # internal endpoints do not exist in prod


def test_preview_validation() -> None:
    bad = {**LUCKNOW_BODY, "birth": {**LUCKNOW_BODY["birth"], "date": "1700-01-01"}}
    r = client.post("/v1/charts/preview", json=bad, headers=TESTER)
    assert r.status_code == 422 and r.json()["code"] == "birth_outside_range"
    bad_tz = {
        **LUCKNOW_BODY,
        "birth": {
            **LUCKNOW_BODY["birth"],
            "place": {**LUCKNOW_BODY["birth"]["place"], "timezone": "Mars/Base"},
        },
    }
    r = client.post("/v1/charts/preview", json=bad_tz, headers=TESTER)
    assert r.status_code == 422 and r.json()["errors"][0]["loc"] == "body.birth.place.timezone"
    r = client.post("/v1/charts/preview", json={**LUCKNOW_BODY, "extra": 1}, headers=TESTER)
    assert r.status_code == 422


def test_preview_manual_offset() -> None:
    body = {**LUCKNOW_BODY, "birth": {**LUCKNOW_BODY["birth"], "utc_offset": "+04:51"}}
    data = client.post("/v1/charts/preview", json=body, headers=TESTER).json()["data"]
    assert data["chart"]["moment"]["manual_offset_used"] is True


def test_signed_out_problem_is_localised() -> None:
    r = client.get(
        "/v1/profiles/3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01", headers={"Accept-Language": "hi"}
    )
    assert r.status_code == 401
    assert r.json()["code"] == "unauthorized"
    assert r.json()["title"] == "कृपया आगे बढ़ने के लिए साइन इन करें"
    assert r.headers["www-authenticate"].startswith("Bearer")


def test_unknown_route_is_problem() -> None:
    r = client.get("/v1/nope")
    assert r.status_code == 404 and r.json()["code"] == "not_found"


# ---------------------------------------------------------------- Stage 3 additions


def test_preview_includes_panchang_transits_ashtakavarga() -> None:
    data = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers=TESTER).json()["data"]
    p = data["panchang_at_birth"]
    assert p["date"] == "1990-05-15" and p["tithis"][0]["key"].startswith("tithi.")
    tr = data["transits"]
    assert tr["at"].startswith("2026-11-10T06:00")
    assert tr["saturn"]["moon_sign"] == 9 and tr["saturn"]["dhaiya_active"] is True
    assert data["ashtakavarga"]["total"] == 337


def test_preview_before_sunrise_uses_previous_hindu_day() -> None:
    body = {**LUCKNOW_BODY, "birth": {**LUCKNOW_BODY["birth"], "time": "04:00:00"}}
    data = client.post("/v1/charts/preview", json=body, headers=TESTER).json()["data"]
    assert data["panchang_at_birth"]["date"] == "1990-05-14"


MATCH_BODY: dict[str, Any] = {
    "bride": {
        "date": "1992-08-21",
        "time": "07:15:00",
        "place": {
            "name": "Mumbai",
            "latitude": 19.0728,
            "longitude": 72.8826,
            "timezone": "Asia/Kolkata",
        },
    },
    "groom": LUCKNOW_BODY["birth"],
}


def test_matching_preview() -> None:
    r = client.post("/v1/matching/preview", json=MATCH_BODY, headers=TESTER)
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert [k["koota"] for k in data["kootas"]] == [
        "varna", "vashya", "tara", "yoni", "graha_maitri", "gana", "bhakoot", "nadi",
    ]  # fmt: skip
    assert data["total"] == sum(k["points"] for k in data["kootas"]) == 9.5
    assert data["max_total"] == 36
    assert all(k["explanation_key"].startswith("matching.") for k in data["kootas"])
    assert data["disclaimer"]


def test_matching_preview_hindi_disclaimer_and_role() -> None:
    r = client.post(
        "/v1/matching/preview", json=MATCH_BODY, headers={**TESTER, "Accept-Language": "hi"}
    )
    assert "ज्योतिषीय" in r.json()["data"]["disclaimer"]
    assert client.post("/v1/matching/preview", json=MATCH_BODY).status_code == 401


def test_matching_preview_validation_points_at_person() -> None:
    bad = {**MATCH_BODY, "groom": {**MATCH_BODY["groom"], "date": "1700-01-01"}}
    r = client.post("/v1/matching/preview", json=bad, headers=TESTER)
    assert r.status_code == 422 and r.json()["errors"][0]["loc"] == "body.groom.date"


def test_preview_month_system_from_region() -> None:
    up = {
        **LUCKNOW_BODY,
        "birth": {
            **LUCKNOW_BODY["birth"],
            "place": {**LUCKNOW_BODY["birth"]["place"], "region": "IN.36"},
        },
    }
    p = client.post("/v1/charts/preview", json=up, headers=TESTER).json()["data"][
        "panchang_at_birth"
    ]
    assert p["region"] == "IN.36" and p["month_system_reason"] == "region"
    assert p["month"] == p["month_purnimanta"]
    assert {p["month_amanta"]["system"], p["month_purnimanta"]["system"]} == {
        "amanta",
        "purnimanta",
    }
    pref = {**up, "panchang_settings": {"month_system": "amanta"}}
    q = client.post("/v1/charts/preview", json=pref, headers=TESTER).json()["data"][
        "panchang_at_birth"
    ]
    assert q["month"] == q["month_amanta"] and q["month_system_reason"] == "user"


def test_matching_preview_scores_flags_and_severity() -> None:
    data = client.post("/v1/matching/preview", json=MATCH_BODY, headers=TESTER).json()["data"]
    nadi = next(k for k in data["kootas"] if k["koota"] == "nadi")
    assert nadi["raw_score"] == 0 and nadi["dosha"] and not nadi["cancelled"]
    assert "matching.flag.nadi_dosha" in data["flags"]
    assert data["total"] == data["total_raw"]
    assert data["tables_version"] == "matching-tables-1"
    assert data["bride_manglik"]["severity"] in ("none", "mild", "strong")
    assert data["bride_manglik"]["status_key"].startswith("manglik.status.")


# ---------------------------------------------------------------- Stage 4: findings


def test_meta_ruleset_version_is_the_loaded_library() -> None:
    from rules.findings import default_library

    v = client.get("/v1/version").json()
    assert v["data"]["ruleset_version"] == v["meta"]["ruleset_version"] == default_library().version


def test_preview_includes_findings() -> None:
    r = client.post(
        "/v1/charts/preview", json=LUCKNOW_BODY, headers={**TESTER, "Accept-Language": "hi"}
    )
    data = r.json()["data"]
    f = data["findings"]
    ids = {a["rule_id"] for a in f["active"]}
    assert {"yoga.sasa", "yoga.gaja_kesari", "raja_yoga.lords_10_5"} <= ids
    assert f["ruleset_version"] == default_library().version
    assert set(f["life_area_scores"]) == {
        "career", "wealth", "love_marriage", "health", "family", "education", "travel", "spirituality",
    }  # fmt: skip
    assert {d["rule_id"] for d in f["doshas"]} >= {"dosha.manglik", "dosha.shrapit"}
    assert all(rem["requires_disclaimer"] for rem in f["remedies"])
    assert "ज्योतिषीय" in data["disclaimer"]
    sasa = next(a for a in f["active"] if a["rule_id"] == "yoga.sasa")
    assert sasa["reasons"] and sasa["activation"] and sasa["source"]["verified"] is False


# ---------------------------------------------------------------- Stage 5: languages

DEVANAGARI = range(0x0900, 0x0980)


def _deva(text: str) -> bool:
    return any(ord(c) in DEVANAGARI for c in text)


def test_preview_text_follows_accept_language() -> None:
    from content.templates import template_version

    en = client.post("/v1/charts/preview", json=LUCKNOW_BODY, headers=TESTER).json()
    hi = client.post(
        "/v1/charts/preview",
        json=LUCKNOW_BODY,
        headers={**TESTER, "Accept-Language": "hi-IN,hi;q=0.9,en;q=0.5"},
    ).json()
    assert en["meta"]["language"] == "en" and hi["meta"]["language"] == "hi"
    assert hi["meta"]["template_version"] == template_version() == "1.3.0"
    assert en["meta"]["template_version"] == "1.3.0"
    f_en, f_hi = en["data"]["findings"], hi["data"]["findings"]
    assert f_hi["language"] == "hi" and f_hi["template_version"] == "1.3.0"
    assert [r["rule_id"] for r in f_en["active"]] == [r["rule_id"] for r in f_hi["active"]]
    for r in f_hi["active"]:
        assert _deva(r["name"]) and _deva(r["interpretation"]), r["rule_id"]
        assert all(_deva(x) for x in r["reason_texts"]), r["rule_id"]
    for r in f_en["active"]:
        assert not _deva(r["interpretation"]) and r["reason_texts"]
    assert all(_deva(a["name"]) and _deva(a["text"]) for a in f_hi["life_areas"])
    assert all(_deva(x["text"]) and _deva(x["for_text"]) for x in f_hi["remedies"])
    assert _deva(f_hi["disclaimer"]) and _deva(hi["data"]["disclaimer"])
    assert hi["data"]["findings"]["active"][0]["reasons"][0]["key"].startswith("reason.")


def test_unserved_language_falls_back_to_english() -> None:
    r = client.post(
        "/v1/charts/preview", json=LUCKNOW_BODY, headers={**TESTER, "Accept-Language": "ta"}
    ).json()
    assert r["meta"]["language"] == "en"


def test_matching_preview_text_in_hindi() -> None:
    hi = client.post(
        "/v1/matching/preview", json=MATCH_BODY, headers={**TESTER, "Accept-Language": "hi"}
    ).json()
    text = hi["data"]["text"]
    assert text["language"] == "hi" and _deva(text["verdict"])
    assert len(text["kootas"]) == 8
    assert all(_deva(k["name"]) and _deva(k["explanation"]) for k in text["kootas"])
    assert _deva(text["bride_manglik"]["status"])


def test_problem_title_in_hindi() -> None:
    r = client.post("/v1/charts/preview", json={}, headers={**TESTER, "Accept-Language": "hi"})
    assert r.status_code == 422 and _deva(r.json()["title"])
    assert r.headers["content-language"] == "hi"


# ---------------------------------------------------------------- Stage 6: horoscopes and images

HORO_BODY: dict[str, Any] = {
    **{k: LUCKNOW_BODY[k] for k in ("birth",)},
    "period": "weekly",
    "date": "2026-11-21",
}


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_personal_horoscope_preview(lang: str) -> None:
    r = client.post(
        "/v1/horoscope/preview", json=HORO_BODY, headers={**TESTER, "Accept-Language": lang}
    )
    assert r.status_code == 200, r.text
    body = r.json()
    h, meta = body["data"], body["meta"]
    assert (
        meta["language"] == lang and meta["template_version"] == h["versions"]["template_version"]
    )
    assert h["kind"] == "personal" and h["period"] == "weekly"
    assert (h["start"], h["end"]) == ("2026-11-15", "2026-11-21")
    assert len(h["areas"]) == 8 and h["key_dates"] and h["dasha"] and h["disclaimer"]
    assert h["versions"]["scoring_version"] == "scoring-1"
    if lang == "hi":
        assert _deva(h["summary"]) and _deva(h["areas"][0]["text"])
    assert client.post("/v1/horoscope/preview", json=HORO_BODY).status_code == 401


def test_generic_horoscope_preview_and_public() -> None:
    r = client.get(
        "/v1/horoscope/leo/preview",
        params={"period": "monthly", "date": "2026-11-21"},
        headers={**TESTER, "Accept-Language": "hi"},
    )
    assert r.status_code == 200 and r.json()["data"]["moon_sign"] == 5
    assert r.json()["data"]["kind"] == "generic" and _deva(r.json()["data"]["summary"])
    assert client.get("/v1/horoscope/leo/preview").status_code == 401
    pub = client.get("/v1/horoscope/leo", params={"period": "daily", "date": "2026-11-21"})
    assert pub.status_code == 200 and pub.headers["cache-control"].startswith("public, max-age=")
    assert pub.json()["data"]["summary"]


def test_personal_yearly_is_varshphal() -> None:
    r = client.post("/v1/horoscope/preview", json={**HORO_BODY, "period": "yearly"}, headers=TESTER)
    h = r.json()["data"]
    assert h["varshphal"]["completed_years"] == 36
    assert h["start"] == h["varshphal"]["solar_return"][:10]


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_chart_image_preview(lang: str) -> None:
    body = {"birth": LUCKNOW_BODY["birth"], "division": 9, "style": "south", "theme": "dark"}
    r = client.post(
        "/v1/charts/preview/image", json=body, headers={**TESTER, "Accept-Language": lang}
    )
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml")
    assert r.headers["x-engine-version"] and r.headers["content-language"] == lang
    assert len(r.content) < 30 * 1024 and b"<svg" in r.content
    bad = client.post("/v1/charts/preview/image", json={**body, "division": 5}, headers=TESTER)
    assert bad.status_code == 422
    png = client.post(
        "/v1/charts/preview/image", json={**body, "format": "png", "scale": 2}, headers=TESTER
    )
    from render.png import available

    if available():
        assert png.status_code == 200 and png.content[:4] == b"\x89PNG"
    else:
        assert png.status_code == 503 and png.json()["code"] == "png_unavailable"
