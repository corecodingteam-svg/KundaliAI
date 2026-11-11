"""Firebase ID token verification with mocked tokens (Stage 8): valid,
expired, wrong project, wrong issuer, forged, missing, malformed, wrong
role, reserved uids and an unreachable key endpoint. Uses endpoints that
need no database (place search, previews, admin templates)."""

from __future__ import annotations

from functools import partial
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.routers import places
from api.settings import Settings
from engine.geo import PlaceIndex, search_places
from tests.security.firebase_tokens import Tokens, firebase  # noqa: F401 (fixture)
from tests.settings_patch import use_settings

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "places_sample.jsonl.gz"
SEARCH = "/v1/places/search?q=Lucknow"
PREVIEW = "/v1/charts/preview"
ADMIN = "/v1/admin/templates?limit=1"
BODY = {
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


@pytest.fixture(autouse=True)
def staging(monkeypatch: pytest.MonkeyPatch) -> None:
    """Staging: Firebase is the only way in (no dev headers, no console token)."""
    use_settings(monkeypatch, Settings(env="staging", console_api_token="tok"))
    monkeypatch.setattr(places, "engine_search", partial(search_places, index=PlaceIndex(FIXTURE)))


def _code(r: object) -> tuple[int, str]:
    body = r.json()  # type: ignore[attr-defined]
    return r.status_code, body.get("code", "")  # type: ignore[attr-defined]


def test_valid_token(firebase: Tokens) -> None:
    r = client.get(SEARCH, headers=firebase.bearer("uid-valid"))
    assert r.status_code == 200, r.text
    assert r.json()["data"]["items"][0]["name"] == "Lucknow"


def test_missing_token() -> None:
    r = client.get(SEARCH)
    assert _code(r) == (401, "unauthorized")
    assert r.headers["www-authenticate"].startswith("Bearer")


def test_expired_token(firebase: Tokens) -> None:
    token = firebase.make(issued_ago=7200, expires_in=3600)
    r = client.get(SEARCH, headers={"Authorization": f"Bearer {token}"})
    assert _code(r) == (401, "token_expired")


def test_wrong_project(firebase: Tokens) -> None:
    r = client.get(SEARCH, headers=firebase.bearer(project="someone-elses-project"))
    assert _code(r) == (401, "invalid_token")


def test_wrong_issuer(firebase: Tokens) -> None:
    r = client.get(SEARCH, headers=firebase.bearer(issuer="https://evil.example/kundalipro"))
    assert _code(r) == (401, "invalid_token")


def test_forged_signature(firebase: Tokens) -> None:
    r = client.get(SEARCH, headers=firebase.bearer(forged=True))
    assert _code(r) == (401, "invalid_token")


def test_unknown_key_id(firebase: Tokens) -> None:
    r = client.get(SEARCH, headers=firebase.bearer(kid="rotated-away"))
    assert _code(r) == (401, "invalid_token")


@pytest.mark.parametrize(
    "header", ["Bearer", "Bearer ", "Basic dXNlcjpwYXNz", "Token abc", "Bearer not.a.jwt"]
)
def test_malformed_header(firebase: Tokens, header: str) -> None:
    assert _code(client.get(SEARCH, headers={"Authorization": header}))[0] == 401


def test_token_from_the_future(firebase: Tokens) -> None:
    r = client.get(SEARCH, headers=firebase.bearer(issued_ago=-3600))
    assert r.status_code == 401


@pytest.mark.parametrize("uid", ["console", "console:abc", "import:x", "dev:alice"])
def test_reserved_uids_are_refused(firebase: Tokens, uid: str) -> None:
    """Internal (non-Firebase) users can never be impersonated by a token."""
    assert _code(client.get(SEARCH, headers=firebase.bearer(uid)))[0] == 401


def test_key_endpoint_down_is_503(firebase: Tokens) -> None:
    firebase.certs_down = True
    assert _code(client.get(SEARCH, headers=firebase.bearer())) == (503, "auth_unavailable")


def test_error_never_echoes_the_token(firebase: Tokens) -> None:
    token = firebase.make(project="other")
    r = client.get(SEARCH, headers={"Authorization": f"Bearer {token}"})
    assert token not in r.text and token[:20] not in r.text


# ---------------------------------------------------------------- roles


def test_plain_user_cannot_use_tester_or_admin_endpoints(firebase: Tokens) -> None:
    user = firebase.bearer("uid-user")
    assert _code(client.post(PREVIEW, json=BODY, headers=user)) == (403, "forbidden")
    assert _code(client.get(ADMIN, headers=user)) == (403, "forbidden")


def test_unknown_role_claim_is_a_plain_user(firebase: Tokens) -> None:
    h = firebase.bearer("uid-odd", role="superuser")
    assert client.post(PREVIEW, json=BODY, headers=h).status_code == 403


def test_tester_claim(firebase: Tokens) -> None:
    tester = firebase.bearer("uid-tester", role="tester")
    assert client.post(PREVIEW, json=BODY, headers=tester).status_code == 200
    assert _code(client.get(ADMIN, headers=tester)) == (403, "forbidden")


def test_admin_claim(firebase: Tokens) -> None:
    admin = firebase.bearer("uid-admin", role="admin")
    assert client.post(PREVIEW, json=BODY, headers=admin).status_code == 200
    r = client.get(ADMIN, headers=admin)
    assert r.status_code == 200 and r.json()["data"]["items"]


def test_dev_shortcuts_ignored_outside_dev(firebase: Tokens) -> None:
    for headers in ({"X-Dev-Role": "admin"}, {"X-Dev-User": "x"}, {"X-Console-Token": "tok"}):
        assert client.get(SEARCH, headers=headers).status_code == 401
        assert client.get(ADMIN, headers=headers).status_code == 401


def test_prod_hides_internal_but_keeps_admin(
    firebase: Tokens, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_settings(monkeypatch, Settings(env="prod"))
    tester = firebase.bearer("uid-tester", role="tester")
    admin = firebase.bearer("uid-admin", role="admin")
    assert client.post(PREVIEW, json=BODY, headers=tester).status_code == 404
    assert client.post(PREVIEW, json=BODY, headers=admin).status_code == 404
    assert client.get(ADMIN, headers=admin).status_code == 200
    assert client.get(ADMIN, headers=tester).status_code == 403


def test_public_endpoints_need_no_token() -> None:
    for path in ("/v1/health", "/v1/version", "/v1/notices"):
        assert client.get(path).status_code == 200, path
    r = client.get("/v1/panchang", params={"lat": 26.85, "lng": 80.95, "date": "2026-11-10"})
    assert r.status_code == 200, r.text


def test_emulator_variable_outside_dev_refuses_tokens(
    firebase: Tokens, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FIREBASE_AUTH_EMULATOR_HOST", "127.0.0.1:9099")
    assert _code(client.get(SEARCH, headers=firebase.bearer())) == (503, "auth_unavailable")
