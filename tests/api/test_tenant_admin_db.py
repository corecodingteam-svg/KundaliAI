"""Tenant administration against PostgreSQL (api.tenant_admin, /v1/admin/tenants): register a
tenant and get its Client ID + Client Secret once, call the API with them, disable and enable
access, rotate, edit, the audit log, and admins only. Needs KUNDALI_TEST_DATABASE_URL (skipped
without a server)."""

from __future__ import annotations

import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import make_url

from api import tenants
from api.main import app
from api.settings import Settings
from db import models as m
from tests.db.test_database import ADMIN_URL, _alembic, _reachable
from tests.settings_patch import use_settings

pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(
        not _reachable(), reason="PostgreSQL not reachable (KUNDALI_TEST_DATABASE_URL)"
    ),
]
ADMIN = {"X-Dev-User": "owner", "X-Dev-Role": "admin"}


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    from alembic import command

    name = f"kundali_tenants_{uuid.uuid4().hex[:10]}"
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
def client(db_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    use_settings(
        monkeypatch, Settings(env="dev", database_url=db_url, redis_url="redis://127.0.0.1:1/0")
    )
    tenants.clear_cache()
    yield TestClient(app)
    tenants.clear_cache()


def _creds(data: dict[str, str]) -> dict[str, str]:
    return {"X-Client-Id": data["client_id"], "X-Client-Secret": data["client_secret"]}


def _register(client: TestClient, slug: str, **extra: object) -> dict:
    r = client.post(
        "/v1/admin/tenants", json={"slug": slug, "name": slug.title(), **extra}, headers=ADMIN
    )
    assert r.status_code == 201, r.text
    return dict(r.json()["data"])


def test_register_list_and_call(client: TestClient, db_url: str) -> None:
    data = _register(client, "partner-one", rate_limit_per_minute=120)
    assert data["client_id"].startswith("kp_") and len(data["client_secret"]) > 30
    assert data["tenant"]["client_id"] == data["client_id"]
    assert data["tenant"]["is_active"] and data["tenant"]["rate_limit_per_minute"] == 120

    listed = client.get("/v1/admin/tenants", headers=ADMIN).json()["data"]["items"]
    row = next(t for t in listed if t["slug"] == "partner-one")
    assert "client_secret" not in row and row["client_id"] == data["client_id"]

    me = client.get("/v1/tenant/me", headers={**_creds(data), "X-Tenant-User": "u1"})
    assert me.status_code == 200, me.text
    assert me.json()["data"]["uid"] == "tenant:partner-one:u1"

    engine = create_engine(db_url)
    with engine.connect() as c:
        stored = c.execute(select(m.Tenant).where(m.Tenant.slug == "partner-one")).one()
        actions = [r.action for r in c.execute(select(m.AuditLog.action, m.AuditLog.actor))]
    engine.dispose()
    assert data["client_secret"] not in stored.key_hash
    assert "tenant_create" in actions


def test_duplicate_and_bad_slug(client: TestClient) -> None:
    _register(client, "partner-dup")
    r = client.post("/v1/admin/tenants", json={"slug": "partner-dup", "name": "X"}, headers=ADMIN)
    assert r.status_code == 409 and r.json()["code"] == "tenant_exists"
    r = client.post("/v1/admin/tenants", json={"slug": "Bad Slug", "name": "X"}, headers=ADMIN)
    assert r.status_code == 422


def test_disable_and_enable(client: TestClient) -> None:
    data = _register(client, "partner-toggle")
    off = client.patch("/v1/admin/tenants/partner-toggle", json={"is_active": False}, headers=ADMIN)
    assert off.status_code == 200 and off.json()["data"]["is_active"] is False
    r = client.get("/v1/tenant/me", headers=_creds(data))
    assert r.status_code == 401 and r.json()["code"] == "invalid_api_key"
    on = client.patch("/v1/admin/tenants/partner-toggle", json={"is_active": True}, headers=ADMIN)
    assert on.json()["data"]["is_active"] is True
    assert client.get("/v1/tenant/me", headers=_creds(data)).status_code == 200


def test_rotate_replaces_credentials(client: TestClient) -> None:
    old = _register(client, "partner-rotate")
    r = client.post("/v1/admin/tenants/partner-rotate/rotate", headers=ADMIN)
    assert r.status_code == 200, r.text
    new = r.json()["data"]
    assert new["client_secret"] != old["client_secret"]
    assert new["tenant"]["key_rotated_at"]
    assert client.get("/v1/tenant/me", headers=_creds(old)).status_code == 401
    assert client.get("/v1/tenant/me", headers=_creds(new)).status_code == 200


def test_edit_fields(client: TestClient) -> None:
    _register(client, "partner-edit")
    r = client.patch(
        "/v1/admin/tenants/partner-edit",
        json={"name": "Partner Edited", "rate_limit_per_minute": 50, "role": "tester"},
        headers=ADMIN,
    )
    assert r.status_code == 200, r.text
    d = r.json()["data"]
    assert (d["name"], d["rate_limit_per_minute"], d["role"]) == ("Partner Edited", 50, "tester")
    bad = client.patch("/v1/admin/tenants/partner-edit", json={"role": "admin"}, headers=ADMIN)
    assert bad.status_code == 422  # a tenant can never be made admin
    missing = client.patch("/v1/admin/tenants/nobody", json={"is_active": False}, headers=ADMIN)
    assert missing.status_code == 404 and missing.json()["code"] == "tenant_not_found"


def test_admins_only(client: TestClient) -> None:
    data = _register(client, "partner-guard")
    for headers in ({"X-Dev-User": "t", "X-Dev-Role": "tester"}, _creds(data)):
        assert client.get("/v1/admin/tenants", headers=headers).status_code == 403
        r = client.post("/v1/admin/tenants", json={"slug": "x-y-z", "name": "X"}, headers=headers)
        assert r.status_code == 403


def test_usage_reports(client: TestClient) -> None:
    from api import tenant_usage

    tenant_usage.clear()
    data = _register(client, "partner-usage")
    other = _register(client, "partner-idle")
    for _ in range(3):
        assert client.get("/v1/tenant/me", headers=_creds(data)).status_code == 200
    bad = client.post("/v1/tenant/kundli", json={}, headers=_creds(data))
    assert bad.status_code == 422
    client.get("/v1/tenant/me", headers={**_creds(data), "X-Client-Secret": "wrong"})  # not counted
    tenant_usage.flush()

    r = client.get("/v1/admin/tenants/usage", params={"days": 7}, headers=ADMIN)
    assert r.status_code == 200, r.text
    items = {i["slug"]: i for i in r.json()["data"]["items"]}
    u = items["partner-usage"]
    assert (u["calls"], u["successful"], u["client_errors"], u["server_errors"]) == (4, 3, 1, 0)
    assert u["client_id"] == data["client_id"] and u["last_used_at"] and u["avg_ms"] > 0
    assert items["partner-idle"]["calls"] == 0 and items["partner-idle"]["last_used_at"] is None
    assert other["client_id"] != data["client_id"]

    r = client.get("/v1/admin/tenants/partner-usage/usage", params={"days": 7}, headers=ADMIN)
    assert r.status_code == 200, r.text
    d = r.json()["data"]
    assert len(d["daily"]) == 7 and d["daily"][-1] == {
        "day": d["daily"][-1]["day"],
        "successful": 3,
        "errors": 1,
    }
    routes = {(e["method"], e["route"]): e for e in d["endpoints"]}
    assert routes[("GET", "/v1/tenant/me")]["calls"] == 3
    assert routes[("POST", "/v1/tenant/kundli")]["errors"] == 1
    assert {s["status"]: s["calls"] for s in d["statuses"]} == {200: 3, 422: 1}

    # a second flush adds to the same hourly rows (several API processes)
    client.get("/v1/tenant/me", headers=_creds(data))
    tenant_usage.flush()
    again = client.get("/v1/admin/tenants/partner-usage/usage", headers=ADMIN).json()["data"]
    assert again["totals"]["calls"] == 5

    for path in ("/v1/admin/tenants/usage", "/v1/admin/tenants/partner-usage/usage"):
        assert client.get(path, headers=_creds(data)).status_code == 403
    assert client.get("/v1/admin/tenants/nobody/usage", headers=ADMIN).status_code == 404
