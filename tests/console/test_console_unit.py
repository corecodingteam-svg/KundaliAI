"""Console building blocks: login hashing, config, views, SVG renderer, API auth."""

from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from api.i18n import t
from api.main import app
from api.settings import Settings
from tools.console import views
from tools.console.api_client import ApiClient, ApiError
from tools.console.auth import authenticate, hash_password, verify_password
from tools.console.config import load_config, parse_users
from tools.console.render import chart_svg

BODY: dict[str, Any] = {
    "birth": {
        "date": "1990-08-15",
        "time": "10:30:00",
        "place": {
            "name": "Lucknow",
            "latitude": 26.8467,
            "longitude": 80.9462,
            "timezone": "Asia/Kolkata",
        },
    },
    "include_dasha_tree": True,
    "at": "2026-11-10T06:00:00Z",
}
http = TestClient(app)


def _settings(monkeypatch: pytest.MonkeyPatch, **kw: Any) -> None:
    monkeypatch.setattr("api.deps.get_settings", lambda: Settings(**kw))


# ------------------------------------------------------------- login


def test_password_hash_roundtrip_and_salt() -> None:
    h1, h2 = hash_password("correct horse", iterations=1000), hash_password(
        "correct horse", iterations=1000
    )
    assert h1 != h2 and h1.startswith("pbkdf2_sha256$1000$")
    assert verify_password("correct horse", h1)
    assert not verify_password("wrong", h1)
    assert not verify_password("x", "garbage")


def test_authenticate_unknown_user_and_bad_password() -> None:
    users = {"asha": hash_password("pw-123456", iterations=1000)}
    assert authenticate(users, "asha", "pw-123456")
    assert authenticate(users, " asha ", "pw-123456")
    assert not authenticate(users, "asha", "nope")
    assert not authenticate(users, "ravi", "pw-123456")
    assert not authenticate({}, "", "")


def test_parse_users_and_config(monkeypatch: pytest.MonkeyPatch) -> None:
    assert parse_users("a:h1; b:h2;") == {"a": "h1", "b": "h2"}
    with pytest.raises(ValueError):
        parse_users("nohash")
    monkeypatch.setenv("KUNDALI_API_URL", "http://api:8000/")
    monkeypatch.setenv("KUNDALI_ENV", "staging")
    monkeypatch.setenv("KUNDALI_CONSOLE_USERS", "a:h1")
    cfg = load_config()
    assert cfg.api_url == "http://api:8000" and cfg.env == "staging" and cfg.users == {"a": "h1"}


# ------------------------------------------------------------- API auth for internal endpoints


def test_console_token_grants_tester_in_staging(monkeypatch: pytest.MonkeyPatch) -> None:
    _settings(monkeypatch, env="staging", console_api_token="s3cret")
    ok = http.post("/v1/charts/preview", json=BODY, headers={"X-Console-Token": "s3cret"})
    assert ok.status_code == 200, ok.text
    assert http.post("/v1/charts/preview", json=BODY).status_code == 401
    assert (
        http.post("/v1/charts/preview", json=BODY, headers={"X-Console-Token": "nope"}).status_code
        == 401
    )
    # X-Dev-Role is a dev-only shortcut
    assert (
        http.post("/v1/charts/preview", json=BODY, headers={"X-Dev-Role": "tester"}).status_code
        == 401
    )


def test_preview_endpoints_closed_in_prod_even_with_token(monkeypatch: pytest.MonkeyPatch) -> None:
    _settings(monkeypatch, env="prod", console_api_token="s3cret")
    for path in ("/v1/charts/preview", "/v1/matching/preview"):
        r = http.post(path, json=BODY, headers={"X-Console-Token": "s3cret", "X-Dev-Role": "admin"})
        assert r.status_code == 401


def test_token_without_configured_secret_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    _settings(monkeypatch, env="dev", console_api_token=None)
    r = http.post("/v1/charts/preview", json=BODY, headers={"X-Console-Token": "anything"})
    assert r.status_code == 401


def test_client_raises_problem_details(monkeypatch: pytest.MonkeyPatch) -> None:
    _settings(monkeypatch, env="staging", console_api_token="s3cret")
    with pytest.raises(ApiError) as err:
        ApiClient(token="wrong", http=http).chart_preview(BODY)
    assert err.value.status == 401 and err.value.code


def test_client_turns_transport_failure_into_api_error() -> None:
    with pytest.raises(ApiError) as err:
        ApiClient("http://127.0.0.1:1", token="t").chart_preview(BODY)
    assert err.value.status == 0 and err.value.code == "api_unreachable"


# ------------------------------------------------------------- views + render on a real response


@pytest.fixture(scope="module")
def resp() -> dict[str, Any]:
    r = http.post("/v1/charts/preview", json=BODY, headers={"X-Dev-Role": "tester"})
    assert r.status_code == 200, r.text
    return dict(r.json())


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_views_build_every_table(resp: dict[str, Any], lang: str) -> None:
    data = resp["data"]
    summary = dict(views.summary_rows(resp, t, lang))
    assert summary[t("console.lagna", lang)].startswith(t("sign.libra", lang))
    assert len(views.planet_rows(data["chart"], t, lang)) == 10
    houses = views.house_rows(data["chart"], t, lang)
    assert [h[t("console.col.house", lang)] for h in houses] == list(range(1, 13))
    rows, ok = views.ashtakavarga_rows(data["ashtakavarga"], t, lang)
    assert ok and len(rows) == 8 and rows[-1][t("console.col.total", lang)] == 337
    found = views.finding_rows(data["findings"], t, lang)
    assert found and all(r[t("console.col.interpretation", lang)] for r in found)


def test_dasha_tree_marks_exactly_one_current_path(resp: dict[str, Any]) -> None:
    from datetime import datetime

    tree = resp["data"]["dasha"]["vimshottari_tree"]
    assert len(tree) >= 9 and all(len(m["children"]) == 9 for m in tree)
    rows = views.dasha_tree_rows(tree, datetime.fromisoformat("2026-11-10T06:00:00+00:00"), t, "en")
    current = [r for r in rows if r["current"]]
    assert [r["Level"] for r in current] == ["Mahadasha", "Antardasha", "Pratyantar dasha"]
    assert current[1]["Period"].startswith(current[0]["Period"])
    assert resp["data"]["dasha"]["yogini_tree"] and resp["data"]["dasha"]["yogini_mahadashas"]


@pytest.mark.parametrize(
    ("iso", "text"),
    [
        ("PT5H30M", "+05:30"),
        ("PT5H45M", "+05:45"),
        ("-PT4H", "-04:00"),
        ("PT5H21M10S", "+05:21:10"),
        ("PT0S", "+00:00"),
    ],
)
def test_offset_text(iso: str, text: str) -> None:
    assert views.offset_text(iso) == text


@pytest.mark.parametrize("style", ["north", "south"])
def test_chart_svg_contains_every_planet(resp: dict[str, Any], style: str) -> None:
    chart = resp["data"]["chart"]
    abbr = {
        k: t(f"planet_abbr.{k}", "hi")
        for k in (
            "sun",
            "moon",
            "mars",
            "mercury",
            "jupiter",
            "venus",
            "saturn",
            "rahu",
            "ketu",
            "lagna",
        )
    }
    svg = chart_svg(style, chart["lagna"]["sign"], chart["planets"], abbr, "D1")
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    for p in chart["planets"]:
        assert abbr[p["planet"]] in svg
