"""Access-token verification (own accounts): valid, expired, forged, wrong issuer, wrong type,
missing, malformed, roles, reserved uids, missing keys and prod gating. Uses endpoints that need
no database (place search, previews, admin templates); sign-up and sign-in against PostgreSQL
are in tests/api/test_auth_db.py."""

from __future__ import annotations

from functools import partial
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import accounts
from api.main import app
from api.routers import places
from api.settings import Settings
from engine.geo import PlaceIndex, search_places
from tests.security.account_tokens import Tokens, accounts_tokens  # noqa: F401 (fixture)
from tests.settings_patch import use_settings

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "places_sample.jsonl.gz"
SEARCH = "/v1/places/search?q=Lucknow"
PREVIEW = "/v1/charts/preview"
ADMIN = "/v1/admin/templates?limit=1"
SECRET = "c3RhZ2luZy1hdXRoLXNlY3JldC0wMTIzNDU2Nzg5YWJjZGVm"  # base64, 36 bytes
INDEX = "c3RhZ2luZy1lbWFpbC1pbmRleC0wMTIzNDU2Nzg5YWJjZGVm"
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


def _staging(**kw: object) -> Settings:
    return Settings(env="staging", console_api_token="tok", auth_secret=SECRET,
                    email_index_key=INDEX, **kw)  # type: ignore[arg-type]  # fmt: skip


@pytest.fixture(autouse=True)
def staging(monkeypatch: pytest.MonkeyPatch) -> None:
    """Staging: an access token is the only way in (no dev headers, no console token)."""
    use_settings(monkeypatch, _staging())
    accounts.reset_keys()
    monkeypatch.setattr(places, "engine_search", partial(search_places, index=PlaceIndex(FIXTURE)))


def _code(r: object) -> tuple[int, str]:
    body = r.json()  # type: ignore[attr-defined]
    return r.status_code, body.get("code", "")  # type: ignore[attr-defined]


def test_valid_token(accounts_tokens: Tokens) -> None:
    r = client.get(SEARCH, headers=accounts_tokens.bearer("uid-valid"))
    assert r.status_code == 200, r.text
    assert r.json()["data"]["items"][0]["name"] == "Lucknow"


def test_missing_token() -> None:
    r = client.get(SEARCH)
    assert _code(r) == (401, "unauthorized")
    assert r.headers["www-authenticate"].startswith("Bearer")


def test_expired_token(accounts_tokens: Tokens) -> None:
    token = accounts_tokens.make(issued_ago=7200, expires_in=900)
    r = client.get(SEARCH, headers={"Authorization": f"Bearer {token}"})
    assert _code(r) == (401, "token_expired")


def test_wrong_issuer(accounts_tokens: Tokens) -> None:
    r = client.get(SEARCH, headers=accounts_tokens.bearer(issuer="someone-else"))
    assert _code(r) == (401, "invalid_token")


def test_forged_signature(accounts_tokens: Tokens) -> None:
    r = client.get(SEARCH, headers=accounts_tokens.bearer(forged=True))
    assert _code(r) == (401, "invalid_token")


def test_refresh_token_is_not_an_access_token(accounts_tokens: Tokens) -> None:
    r = client.get(SEARCH, headers=accounts_tokens.bearer(typ="refresh"))
    assert _code(r) == (401, "invalid_token")


def test_token_signed_with_the_dev_key_is_refused_in_staging(
    accounts_tokens: Tokens, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_settings(monkeypatch, Settings(env="dev"))
    accounts.reset_keys()
    dev_token = accounts_tokens.make()
    use_settings(monkeypatch, _staging())
    accounts.reset_keys()
    r = client.get(SEARCH, headers={"Authorization": f"Bearer {dev_token}"})
    assert _code(r) == (401, "invalid_token")


@pytest.mark.parametrize(
    "header", ["Bearer", "Bearer ", "Basic dXNlcjpwYXNz", "Token abc", "Bearer not.a.jwt"]
)
def test_malformed_header(header: str) -> None:
    assert _code(client.get(SEARCH, headers={"Authorization": header}))[0] == 401


def test_token_from_the_future(accounts_tokens: Tokens) -> None:
    r = client.get(SEARCH, headers=accounts_tokens.bearer(issued_ago=-3600))
    assert r.status_code == 401


@pytest.mark.parametrize("uid", ["console", "console:abc", "import:x", "dev:alice"])
def test_reserved_uids_are_refused(accounts_tokens: Tokens, uid: str) -> None:
    """Internal users (console subjects, imports, dev callers) can never be impersonated."""
    assert _code(client.get(SEARCH, headers=accounts_tokens.bearer(uid)))[0] == 401


def test_missing_keys_outside_dev_are_503(
    accounts_tokens: Tokens, monkeypatch: pytest.MonkeyPatch
) -> None:
    token = accounts_tokens.make()
    use_settings(monkeypatch, Settings(env="prod"))
    accounts.reset_keys()
    r = client.get(SEARCH, headers={"Authorization": f"Bearer {token}"})
    assert _code(r) == (503, "auth_unavailable")


def test_error_never_echoes_the_token(accounts_tokens: Tokens) -> None:
    token = accounts_tokens.make(forged=True)
    r = client.get(SEARCH, headers={"Authorization": f"Bearer {token}"})
    assert token not in r.text and token[:20] not in r.text


# ---------------------------------------------------------------- roles


def test_plain_user_cannot_use_tester_or_admin_endpoints(accounts_tokens: Tokens) -> None:
    user = accounts_tokens.bearer("uid-user")
    assert _code(client.post(PREVIEW, json=BODY, headers=user)) == (403, "forbidden")
    assert _code(client.get(ADMIN, headers=user)) == (403, "forbidden")


def test_unknown_role_is_a_plain_user(accounts_tokens: Tokens) -> None:
    h = accounts_tokens.bearer("uid-odd", role="superuser")
    assert client.post(PREVIEW, json=BODY, headers=h).status_code == 403


def test_tester_role(accounts_tokens: Tokens) -> None:
    tester = accounts_tokens.bearer("uid-tester", role="tester")
    assert client.post(PREVIEW, json=BODY, headers=tester).status_code == 200
    assert _code(client.get(ADMIN, headers=tester)) == (403, "forbidden")


def test_admin_role(accounts_tokens: Tokens) -> None:
    admin = accounts_tokens.bearer("uid-admin", role="admin")
    assert client.post(PREVIEW, json=BODY, headers=admin).status_code == 200
    r = client.get(ADMIN, headers=admin)
    assert r.status_code == 200 and r.json()["data"]["items"]


def test_dev_shortcuts_ignored_outside_dev() -> None:
    for headers in ({"X-Dev-Role": "admin"}, {"X-Dev-User": "x"}, {"X-Console-Token": "tok"}):
        assert client.get(SEARCH, headers=headers).status_code == 401
        assert client.get(ADMIN, headers=headers).status_code == 401


def test_prod_hides_internal_but_keeps_admin(
    accounts_tokens: Tokens, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_settings(monkeypatch, Settings(env="prod", auth_secret=SECRET, email_index_key=INDEX))
    accounts.reset_keys()
    tester = accounts_tokens.bearer("uid-tester", role="tester")
    admin = accounts_tokens.bearer("uid-admin", role="admin")
    assert client.post(PREVIEW, json=BODY, headers=tester).status_code == 404
    assert client.post(PREVIEW, json=BODY, headers=admin).status_code == 404
    assert client.get(ADMIN, headers=admin).status_code == 200
    assert client.get(ADMIN, headers=tester).status_code == 403


def test_prod_can_serve_internal_endpoints_when_switched_on(
    accounts_tokens: Tokens, monkeypatch: pytest.MonkeyPatch
) -> None:
    use_settings(monkeypatch, Settings(env="prod", auth_secret=SECRET, email_index_key=INDEX,
                                       internal_endpoints_in_prod=True))  # fmt: skip
    accounts.reset_keys()
    tester = accounts_tokens.bearer("uid-tester", role="tester")
    assert client.post(PREVIEW, json=BODY, headers=tester).status_code == 200
    assert _code(client.post(PREVIEW, json=BODY, headers=accounts_tokens.bearer("u"))) == (
        403, "forbidden",
    )  # fmt: skip
    assert client.post(PREVIEW, json=BODY).status_code == 401


def test_public_endpoints_need_no_token() -> None:
    for path in ("/v1/health", "/v1/version", "/v1/notices"):
        assert client.get(path).status_code == 200, path
    r = client.get("/v1/panchang", params={"lat": 26.85, "lng": 80.95, "date": "2026-11-10"})
    assert r.status_code == 200, r.text


# ---------------------------------------------------------------- api.accounts unit checks


def test_password_hash_round_trip_and_rehash() -> None:
    h = accounts.hash_password("a long passphrase", iterations=1000)
    assert h.startswith("pbkdf2_sha256$1000$") and "passphrase" not in h
    assert accounts.verify_password("a long passphrase", h)
    assert not accounts.verify_password("wrong", h)
    assert not accounts.verify_password("a long passphrase", None)
    assert not accounts.verify_password("x", "garbage")
    assert accounts.needs_rehash(h) and not accounts.needs_rehash(accounts.hash_password("x"))


def test_email_normalisation_and_index() -> None:
    assert accounts.normalise_email("  Asha@Example.COM ") == "asha@example.com"
    for bad in ("", "asha", "asha@", "@x.in", "a b@x.in", "asha@x", "a@b@c.in"):
        assert accounts.normalise_email(bad) is None, bad
    i = accounts.email_index("asha@example.com")
    assert len(i) == 64 and "asha" not in i and i == accounts.email_index("asha@example.com")


def test_short_keys_are_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    use_settings(monkeypatch, Settings(env="prod", auth_secret="short", email_index_key=INDEX))
    accounts.reset_keys()
    with pytest.raises(accounts.AuthConfigError):
        accounts.auth_secret()
