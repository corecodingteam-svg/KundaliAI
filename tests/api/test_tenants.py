"""Multi-tenant credentials (api.tenants): Client ID + Client Secret handling, caller resolution and
the tenant endpoints.
The tenant table is replaced by an in-memory stand-in, so no database is needed."""

from __future__ import annotations

import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from api import tenants
from api.main import app
from tests.api.test_api_live import LUCKNOW_BODY

KEY, _ = tenants.new_key()
OTHER_KEY, _ = tenants.new_key()
TENANT = tenants.TenantInfo(uuid.uuid4(), "grahvarta", "user", 600)
OTHER = tenants.TenantInfo(uuid.uuid4(), "partner", "admin", 2)


@pytest.fixture(autouse=True)
def fake_tenants(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    table = {tenants.hash_key(KEY): TENANT, tenants.hash_key(OTHER_KEY): OTHER}
    monkeypatch.setattr(tenants, "_load", lambda h: table.get(h))
    tenants.clear_cache()
    yield
    tenants.clear_cache()


client = TestClient(app)


def creds(key: str) -> dict[str, str]:
    client_id, secret = tenants.split_key(key)
    return {"X-Client-Id": client_id, "X-Client-Secret": secret}


def test_key_format_and_hash() -> None:
    key, prefix = tenants.new_key()
    assert key.startswith(prefix + "_") and prefix.startswith("kp_")
    assert tenants.split_key(key)[0] == prefix
    assert tenants.hash_key(key) != tenants.hash_key(KEY)
    assert len(tenants.hash_key(key)) == 64


def test_slug_rules() -> None:
    assert tenants.valid_slug("grahvarta")
    assert tenants.valid_slug("my-app-2")
    assert not tenants.valid_slug("UPPER")
    assert not tenants.valid_slug("-x-")
    assert not tenants.valid_slug("ab")


def test_tenant_users_are_namespaced() -> None:
    assert tenants.tenant_uid("grahvarta", "42") == "tenant:grahvarta:42"
    assert tenants.tenant_uid("grahvarta", None) == "tenant:grahvarta:service"
    assert tenants.tenant_uid("a", "42") != tenants.tenant_uid("b", "42")


def test_me_with_key_and_tenant_user() -> None:
    r = client.get("/v1/tenant/me", headers={**creds(KEY), "X-Tenant-User": "user-7"})
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert data == {"slug": "grahvarta", "uid": "tenant:grahvarta:user-7", "role": "user"}


def test_unknown_or_malformed_credentials_are_401() -> None:
    real_id, real_secret = tenants.split_key(KEY)
    for headers in (
        {"X-Client-Id": real_id, "X-Client-Secret": "wrong"},
        {"X-Client-Id": "kp_deadbeef", "X-Client-Secret": real_secret},
        {"X-Client-Id": "not-an-id", "X-Client-Secret": real_secret},
        {"X-Client-Id": real_id, "X-Client-Secret": "x" * 300},
        {"X-Client-Id": real_id},
        {"X-Client-Secret": real_secret},
    ):
        r = client.get("/v1/tenant/me", headers=headers)
        assert r.status_code == 401, headers
        assert r.json()["code"] == "invalid_api_key"


def test_split_and_join_round_trip() -> None:
    client_id, secret = tenants.split_key(KEY)
    assert tenants.CLIENT_ID_RE.match(client_id)
    assert tenants.join_key(client_id, secret) == KEY
    assert tenants.join_key(" " + client_id + " ", secret + "\n") == KEY
    assert tenants.join_key("kp_XYZ", secret) is None


def test_old_single_api_key_header_is_not_accepted() -> None:
    r = client.get("/v1/tenant/me", headers={"X-Api-Key": KEY})
    assert r.status_code == 401  # X-Api-Key is no longer read: the call has no credentials


def test_bad_tenant_user_is_400() -> None:
    r = client.get("/v1/tenant/me", headers={**creds(KEY), "X-Tenant-User": "a b/c"})
    assert r.status_code == 400
    assert r.json()["code"] == "invalid_tenant_user"


def test_tenant_key_never_grants_admin() -> None:
    r = client.get("/v1/tenant/me", headers=creds(OTHER_KEY))
    assert r.json()["data"]["role"] == "tester"


def test_tenant_rate_limit() -> None:
    codes = [client.get("/v1/tenant/me", headers=creds(OTHER_KEY)).status_code for _ in range(3)]
    assert codes[:2] == [200, 200] and codes[2] == 429


def test_tenant_endpoints_refuse_non_tenant_users() -> None:
    r = client.get("/v1/tenant/me", headers={"X-Dev-User": "plain"})
    assert r.status_code == 403
    assert r.json()["code"] == "tenant_key_required"


def test_full_kundli() -> None:
    r = client.post("/v1/tenant/kundli", json=LUCKNOW_BODY, headers=creds(KEY))
    assert r.status_code == 200, r.text
    data: dict[str, Any] = r.json()["data"]
    assert data["chart"]["chart"]["lagna"]
    assert len(data["chart"]["vargas"]) >= 16
    assert data["chart"]["dasha"]
    assert data.get("report")


def test_kundli_image_svg() -> None:
    body = {"birth": LUCKNOW_BODY["birth"], "style": "north"}
    r = client.post("/v1/tenant/kundli/image", json=body, headers=creds(KEY))
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("image/svg+xml")


def test_matching() -> None:
    bride = LUCKNOW_BODY["birth"]
    groom = {**LUCKNOW_BODY["birth"], "date": "1992-03-14", "time": "07:45:00"}
    r = client.post(
        "/v1/tenant/matching", json={"bride": bride, "groom": groom}, headers=creds(KEY)
    )
    assert r.status_code == 200, r.text
    data: dict[str, Any] = r.json()["data"]
    assert 0 <= data["total"] <= 36
    assert len(data["kootas"]) == 8
    assert data["text"]["verdict"]


def test_matching_needs_a_tenant_key() -> None:
    r = client.post("/v1/tenant/matching", json={}, headers={"X-Dev-User": "plain"})
    assert r.status_code == 403


def test_usage_hour_bucket_is_india_time() -> None:
    from datetime import UTC, datetime

    from api import tenant_usage

    b = tenant_usage.hour_bucket(datetime(2026, 12, 1, 18, 45, tzinfo=UTC))  # 00:15 IST, 2 Dec
    assert (b.date().isoformat(), b.hour, b.minute) == ("2026-12-02", 0, 0)
    w = tenant_usage.window(7, today=b.date())
    assert w.start.isoformat() == "2026-11-26T00:00:00+05:30"


def test_usage_counts_tenant_calls_only(monkeypatch: pytest.MonkeyPatch) -> None:
    from api import tenant_usage

    tenant_usage.clear()
    monkeypatch.setattr(tenant_usage, "flush", lambda *a, **k: 0)
    client.get("/v1/tenant/me", headers=creds(KEY))
    client.get("/v1/tenant/me", headers=creds(KEY))
    client.get("/v1/tenant/me", headers={"X-Client-Id": "kp_deadbeef", "X-Client-Secret": "x"})
    client.get("/v1/tenant/me", headers={"X-Dev-User": "plain"})
    rows = tenant_usage._take()
    assert len(rows) == 1
    (tid, _, method, route, status), (calls, total_ms, max_ms) = next(iter(rows.items()))
    assert (tid, method, route, status, calls) == (TENANT.id, "GET", "/v1/tenant/me", 200, 2)
    assert 0 < max_ms <= total_ms


def test_usage_timer_writes_counts_of_a_quiet_process(monkeypatch: pytest.MonkeyPatch) -> None:
    import time

    from api import tenant_usage

    tenant_usage.clear()
    written: list[int] = []
    monkeypatch.setattr(
        tenant_usage, "flush", lambda *a, **k: written.append(len(tenant_usage._take())) or 1
    )
    tenant_usage.record(TENANT.id, "GET", "/v1/tenant/me", 200, 5.0)
    tenant_usage.start_flusher(interval=0.05)
    try:
        deadline = time.monotonic() + 2
        while not written and time.monotonic() < deadline:
            time.sleep(0.02)
    finally:
        tenant_usage.stop_flusher()
    assert written and written[0] == 1  # flushed by the timer, with no further calls
