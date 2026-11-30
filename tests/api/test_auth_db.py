"""Own email + password accounts against PostgreSQL: sign-up, sign-in, refresh, sign-out,
password change, the email stored only encrypted and hashed, deletion, roles set with
scripts/set_role.py, and the console endpoints in prod when switched on. Needs
KUNDALI_TEST_DATABASE_URL (skipped without a server)."""

from __future__ import annotations

import sys
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from api import accounts
from api.main import app
from api.settings import Settings
from db import models as m
from tests.db.test_database import ADMIN_URL, _alembic, _reachable
from tests.settings_patch import use_settings

ROOT = Path(__file__).resolve().parents[2]
pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(
        not _reachable(), reason="PostgreSQL not reachable (KUNDALI_TEST_DATABASE_URL)"
    ),
]
PW = "a long passphrase"


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    from alembic import command

    name = f"kundali_auth_{uuid.uuid4().hex[:10]}"
    admin = create_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'CREATE DATABASE "{name}"'))
    url = make_url(ADMIN_URL).set(database=name).render_as_string(hide_password=False)
    command.upgrade(_alembic(url), "head")
    try:
        yield url
    finally:
        with admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        admin.dispose()


@pytest.fixture
def client(db_url: str, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    use_settings(
        monkeypatch, Settings(env="dev", database_url=db_url, redis_url="redis://127.0.0.1:1/0")
    )
    accounts.reset_keys()
    return TestClient(app)


@pytest.fixture
def session(db_url: str) -> Iterator[Session]:
    engine = create_engine(db_url)
    s = sessionmaker(bind=engine, expire_on_commit=False)()
    yield s
    s.close()
    engine.dispose()


def _email() -> str:
    return f"Asha.{uuid.uuid4().hex[:8]}@Example.com"


def _ok(r: Any, status: int = 200) -> dict[str, Any]:
    assert r.status_code == status, r.text
    return dict(r.json()["data"])


def _bearer(sess: dict[str, Any]) -> dict[str, str]:
    return {"Authorization": f"Bearer {sess['access_token']}"}


def test_register_login_me_and_email_stored_encrypted(client: TestClient, session: Session) -> None:
    email = _email()
    s = _ok(
        client.post("/v1/auth/register", json={"email": email, "password": PW, "language": "hi"}),
        201,
    )
    assert s["role"] == "user" and s["token_type"] == "bearer" and s["expires_in"] == 900
    me = _ok(client.get("/v1/me", headers=_bearer(s)))
    assert me["email"] == email.lower() and me["language"] == "hi" and me["role"] == "user"
    row = session.execute(
        text("SELECT uid, email, email_index, password_hash FROM users WHERE id = :i"),
        {"i": s["user_id"]},
    ).one()
    assert row.uid.startswith("u_")
    assert email.lower().encode() not in bytes(row.email)  # ciphertext, not the address
    assert row.email_index == accounts.email_index(email.lower())
    assert row.password_hash.startswith("pbkdf2_sha256$600000$") and PW not in row.password_hash
    # login is case-insensitive on the email
    s2 = _ok(client.post("/v1/auth/login", json={"email": email.upper(), "password": PW}))
    assert s2["user_id"] == s["user_id"]
    audit = session.scalars(
        select(m.AuditLog.action).where(m.AuditLog.entity_id == s["user_id"])
    ).all()
    assert "account.register" in audit


def test_register_errors(client: TestClient) -> None:
    email = _email()
    _ok(client.post("/v1/auth/register", json={"email": email, "password": PW}), 201)
    r = client.post("/v1/auth/register", json={"email": email.lower(), "password": PW})
    assert r.status_code == 409 and r.json()["code"] == "email_taken"
    r = client.post("/v1/auth/register", json={"email": "not-an-email", "password": PW})
    assert r.status_code == 422 and r.json()["code"] == "invalid_email"
    r = client.post("/v1/auth/register", json={"email": _email(), "password": "short"})
    assert r.status_code == 422 and r.json()["code"] == "password_too_short"
    r = client.post("/v1/auth/register", json={"email": _email(), "password": PW},
                    headers={"Accept-Language": "hi"})  # fmt: skip
    assert r.status_code == 201


def test_wrong_password_and_unknown_email_look_the_same(client: TestClient) -> None:
    email = _email()
    _ok(client.post("/v1/auth/register", json={"email": email, "password": PW}), 201)
    wrong = client.post("/v1/auth/login", json={"email": email, "password": "not it at all"})
    unknown = client.post("/v1/auth/login", json={"email": _email(), "password": PW})
    for r in (wrong, unknown):
        assert r.status_code == 401 and r.json()["code"] == "invalid_credentials"
    assert wrong.json()["title"] == unknown.json()["title"]
    assert PW not in wrong.text and email.lower() not in wrong.text


def test_refresh_logout_and_password_change(client: TestClient) -> None:
    s = _ok(client.post("/v1/auth/register", json={"email": _email(), "password": PW}), 201)
    r1 = _ok(client.post("/v1/auth/refresh", json={"refresh_token": s["refresh_token"]}))
    assert r1["user_id"] == s["user_id"]
    # an access token is not a refresh token
    r = client.post("/v1/auth/refresh", json={"refresh_token": s["access_token"]})
    assert r.status_code == 401
    # change the password: old refresh tokens die, the new pair works
    new = _ok(client.post("/v1/auth/password", headers=_bearer(r1),
                          json={"current_password": PW, "new_password": "another long one"}))  # fmt: skip
    r = client.post("/v1/auth/refresh", json={"refresh_token": r1["refresh_token"]})
    assert r.status_code == 401 and r.json()["code"] == "token_revoked"
    bad = client.post("/v1/auth/password", headers=_bearer(new),
                      json={"current_password": "wrong one!!", "new_password": "x" * 12})  # fmt: skip
    assert bad.status_code == 401
    assert (
        client.post("/v1/auth/login", json={"email": "x@y.in", "password": PW}).status_code == 401
    )
    # sign out everywhere
    assert client.post("/v1/auth/logout", headers=_bearer(new)).status_code == 204
    r = client.post("/v1/auth/refresh", json={"refresh_token": new["refresh_token"]})
    assert r.status_code == 401 and r.json()["code"] == "token_revoked"


def test_deleting_the_account_deletes_the_login(client: TestClient) -> None:
    email = _email()
    s = _ok(client.post("/v1/auth/register", json={"email": email, "password": PW}), 201)
    _ok(client.delete("/v1/me", headers=_bearer(s)))
    assert client.get("/v1/me", headers=_bearer(s)).status_code == 401
    r = client.post("/v1/auth/login", json={"email": email, "password": PW})
    assert r.status_code == 401
    r = client.post("/v1/auth/refresh", json={"refresh_token": s["refresh_token"]})
    assert r.status_code == 401
    # the email is free again
    _ok(client.post("/v1/auth/register", json={"email": email, "password": PW}), 201)


def test_set_role_script_creates_accounts_and_sets_roles(
    client: TestClient, db_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    sys.path.insert(0, str(ROOT))
    from scripts import set_role

    monkeypatch.setenv("KUNDALI_NEW_PASSWORD", PW)  # the client fixture points settings at db_url
    email = _email()
    assert set_role.main([email, "admin"]) == 1  # no account yet
    assert set_role.main([email, "admin", "--create"]) == 0
    s = _ok(client.post("/v1/auth/login", json={"email": email, "password": PW}))
    assert s["role"] == "admin"
    assert client.get("/v1/admin/templates?limit=1", headers=_bearer(s)).status_code == 200
    assert set_role.main([email, "tester"]) == 0
    s = _ok(client.post("/v1/auth/refresh", json={"refresh_token": s["refresh_token"]}))
    assert s["role"] == "tester"  # the new role arrives with the next refresh
    monkeypatch.setenv("KUNDALI_NEW_PASSWORD", "a different long one")
    assert set_role.main([email, "none", "--password"]) == 0
    r = client.post("/v1/auth/refresh", json={"refresh_token": s["refresh_token"]})
    assert r.status_code == 401  # a password reset signs out everywhere
    s = _ok(
        client.post("/v1/auth/login", json={"email": email, "password": "a different long one"})
    )
    assert s["role"] == "user"
    assert set_role.main(["not-an-email", "admin"]) == 2
