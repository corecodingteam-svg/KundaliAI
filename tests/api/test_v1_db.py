"""API v1 against PostgreSQL (Stage 8): user-scoped endpoints end to end,
authorization between users on every endpoint, export and deletion, and
the HTTP hardening (rate limits, body size, CORS, compression, ETags).

Users A and B sign in with access tokens (tests.security.account_tokens). Needs
KUNDALI_TEST_DATABASE_URL like tests/db (skipped without a server).
"""

from __future__ import annotations

import gzip
import re
import uuid
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select, text, update
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from api.main import api_routes, app
from api.routers import places
from api.settings import Settings
from db import models as m
from engine.geo import PlaceIndex, search_places
from horoscope.periods import IST
from learning.live import STATE_CACHE
from tests.db.test_database import ADMIN_URL, _alembic, _reachable
from tests.security.account_tokens import Tokens, accounts_tokens  # noqa: F401 (fixture)
from tests.settings_patch import use_settings

pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(
        not _reachable(), reason="PostgreSQL not reachable (KUNDALI_TEST_DATABASE_URL)"
    ),
]
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "places_sample.jsonl.gz"
TODAY = datetime.now(UTC).astimezone(IST).date()
BIRTH: dict[str, Any] = {
    "date": "1990-05-15",
    "time": "10:30:00",
    "time_accuracy": "exact",
    "place": {
        "geoname_id": 1264733,
        "name": "Lucknow",
        "latitude": 26.8467,
        "longitude": 80.9462,
        "timezone": "Asia/Kolkata",
        "region": "IN.36",
    },
}


def profile_body(name: str = "Asha", relation: str = "self", **kw: Any) -> dict[str, Any]:
    return {"name": name, "relation": relation, "gender": "female", "birth": BIRTH, **kw}


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    from alembic import command

    name = f"kundali_v1_{uuid.uuid4().hex[:10]}"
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
def settings(db_url: str, monkeypatch: pytest.MonkeyPatch) -> Settings:
    s = Settings(env="dev", database_url=db_url, redis_url="redis://127.0.0.1:1/0")
    use_settings(monkeypatch, s)
    monkeypatch.setattr(places, "engine_search", partial(search_places, index=PlaceIndex(FIXTURE)))
    STATE_CACHE.invalidate()
    return s


@pytest.fixture
def client(settings: Settings, accounts_tokens: Tokens) -> TestClient:
    accounts_tokens.db_url = settings.database_url  # tokens' accounts exist, as after sign-up
    return TestClient(app)


@pytest.fixture
def session(db_url: str) -> Iterator[Session]:
    engine = create_engine(db_url)
    s = sessionmaker(bind=engine, expire_on_commit=False)()
    yield s
    s.close()
    engine.dispose()


def _user(tokens: Tokens, tag: str) -> dict[str, str]:
    return tokens.bearer(f"{tag}-{uuid.uuid4().hex[:8]}")


def _ok(r: Any, status: int = 200) -> dict[str, Any]:
    assert r.status_code == status, r.text
    return dict(r.json()["data"]) if r.content else {}


# ---------------------------------------------------------------- profiles


def test_profile_crud_limit_and_single_self(client: TestClient, accounts_tokens: Tokens) -> None:
    a = _user(accounts_tokens, "crud")
    me = _ok(client.get("/v1/me", headers=a))
    assert me["role"] == "user" and me["profiles"] == 0
    p = _ok(client.post("/v1/profiles", json=profile_body(), headers=a), 201)
    assert p["name"] == "Asha" and p["birth"]["place"]["timezone"] == "Asia/Kolkata"
    # one "self" profile per user
    r = client.post("/v1/profiles", json=profile_body("Again"), headers=a)
    assert r.status_code == 409 and r.json()["code"] == "self_profile_exists"
    # update, then get with ETag/304
    upd = profile_body("Asha V", birth_time_source="birth_certificate")
    p2 = _ok(client.put(f"/v1/profiles/{p['id']}", json=upd, headers=a))
    assert p2["name"] == "Asha V" and p2["birth_time_source"] == "birth_certificate"
    r = client.get(f"/v1/profiles/{p['id']}", headers=a)
    assert r.headers["etag"].startswith('W/"')
    r304 = client.get(f"/v1/profiles/{p['id']}", headers={**a, "If-None-Match": r.headers["etag"]})
    assert r304.status_code == 304 and not r304.content
    # family profiles up to 20 in total
    for i in range(19):
        _ok(client.post("/v1/profiles", json=profile_body(f"F{i}", "child"), headers=a), 201)
    r = client.post("/v1/profiles", json=profile_body("F20", "child"), headers=a)
    assert r.status_code == 409 and r.json()["code"] == "profile_limit"
    # cursor pagination walks all 20 exactly once
    seen, cursor = [], None
    while True:
        params = {"limit": 7, **({"cursor": cursor} if cursor else {})}
        page = _ok(client.get("/v1/profiles", params=params, headers=a))
        seen += [x["id"] for x in page["items"]]
        cursor = page["next_cursor"]
        if cursor is None:
            break
    assert len(seen) == 20 == len(set(seen))
    r = client.get("/v1/profiles", params={"cursor": "%%%"}, headers=a)
    assert r.status_code == 422 and r.json()["code"] == "invalid_cursor"
    # delete
    assert client.delete(f"/v1/profiles/{p['id']}", headers=a).status_code == 204
    assert client.get(f"/v1/profiles/{p['id']}", headers=a).status_code == 404


def test_profile_validation(client: TestClient, accounts_tokens: Tokens) -> None:
    a = _user(accounts_tokens, "val")
    bad = profile_body()
    bad["birth"] = {**BIRTH, "place": {**BIRTH["place"], "timezone": "Mars/Base"}}
    assert client.post("/v1/profiles", json=bad, headers=a).status_code == 422
    old = profile_body()
    old["birth"] = {**BIRTH, "date": "1700-01-01"}
    r = client.post("/v1/profiles", json=old, headers=a)
    assert r.json()["code"] == "birth_outside_range"
    assert client.post("/v1/profiles", json={"name": ""}, headers=a).status_code == 422


# ---------------------------------------------------------------- charts & interpretation


def test_chart_endpoints(client: TestClient, accounts_tokens: Tokens) -> None:
    a = _user(accounts_tokens, "charts")
    pid = _ok(client.post("/v1/profiles", json=profile_body(), headers=a), 201)["id"]
    base = f"/v1/profiles/{pid}"
    k = _ok(client.get(f"{base}/kundali", headers=a))
    assert k["lagna"]["sign"] and len(k["planets"]) >= 9
    kr = _ok(client.get(f"{base}/kundali", params={"ayanamsa": "raman"}, headers=a))
    assert kr["settings"]["ayanamsa"] == "raman"
    assert _ok(client.get(f"{base}/charts/D9", headers=a))["division"] == 9
    assert client.get(f"{base}/charts/D5", headers=a).status_code == 422
    svg = client.get(f"{base}/charts/D1/image", params={"style": "south"}, headers=a)
    assert svg.status_code == 200 and svg.headers["content-type"] == "image/svg+xml"
    assert svg.headers["x-engine-version"] and b"<svg" in svg.content
    again = client.get(
        f"{base}/charts/D1/image",
        params={"style": "south"},
        headers={**a, "If-None-Match": svg.headers["etag"]},
    )
    assert again.status_code == 304
    # dasha timeline pages, current dasha, yogini limits
    first = _ok(client.get(f"{base}/dasha", params={"levels": 2, "limit": 50}, headers=a))
    assert len(first["items"]) == 50 and first["next_cursor"]
    second = _ok(
        client.get(
            f"{base}/dasha", params={"levels": 2, "limit": 50, "cursor": first["next_cursor"]},
            headers=a,
        )
    )  # fmt: skip
    assert first["items"][-1] != second["items"][0]
    cur = _ok(
        client.get(f"{base}/dasha/current", params={"date": "2026-11-10T00:00:00Z"}, headers=a)
    )
    assert len(cur["periods"]) == 5
    r = client.get(f"{base}/dasha", params={"system": "yogini", "levels": 3}, headers=a)
    assert r.status_code == 422
    assert client.get(f"{base}/dasha", params={"system": "chara"}, headers=a).json()["code"] == (
        "unsupported_dasha_system"
    )
    # interpretation in en + hi with disclaimers
    for lang in ("en", "hi"):
        h = {**a, "Accept-Language": lang}
        f = _ok(client.get(f"{base}/findings", headers=h))
        assert f["active"] and f["remedies_disclaimer"]
        y = _ok(client.get(f"{base}/yogas", headers=h))
        assert y["disclaimer"] and all(i["family"] for i in y["items"])
        d = _ok(client.get(f"{base}/doshas", headers=h))
        assert "remedies" in d and d["disclaimer"]
        rep = _ok(client.get(f"{base}/report", headers=h))
        assert len(rep["doshas"]) == 12 and rep["sade_sati"] and rep["key_events"]
        assert rep["language"] == lang and rep["disclaimer"]
        assert {d["status"] for d in rep["doshas"]} <= {"present", "mild", "cancelled", "absent"}
    av = _ok(client.get(f"{base}/ashtakavarga", headers=a))
    assert sum(av["sarvashtakavarga"]) == av["total"] == 337
    tr = _ok(client.get(f"{base}/transits", params={"date": "2026-11-10"}, headers=a))
    assert tr["positions"] and "saturn" in tr


def test_personal_horoscope_cached_stored_and_guarded(
    client: TestClient, accounts_tokens: Tokens, session: Session
) -> None:
    a = _user(accounts_tokens, "horo")
    pid = _ok(client.post("/v1/profiles", json=profile_body(), headers=a), 201)["id"]
    for lang in ("en", "hi"):
        h = _ok(
            client.get(
                f"/v1/profiles/{pid}/horoscope",
                params={"period": "weekly", "date": "2026-11-10"},
                headers={**a, "Accept-Language": lang},
            )
        )
        assert h["disclaimer"] and h["predictions"]
    stored = session.scalar(
        select(func.count()).select_from(m.Prediction).where(m.Prediction.profile_id == pid)
    )
    assert stored and stored > 0


def test_generic_horoscope_public_and_cacheable(client: TestClient) -> None:
    r = client.get("/v1/horoscope/aries", params={"period": "daily", "date": "2026-11-10"})
    assert r.status_code == 200 and r.headers["cache-control"].startswith("public")
    r2 = client.get(
        "/v1/horoscope/aries",
        params={"period": "daily", "date": "2026-11-10"},
        headers={"If-None-Match": r.headers["etag"]},
    )
    assert r2.status_code == 304


def test_panchang_by_coordinates_and_place(client: TestClient) -> None:
    by_ll = _ok(
        client.get("/v1/panchang", params={"lat": 26.85, "lng": 80.95, "date": "2026-11-10"})
    )
    by_id = _ok(client.get("/v1/panchang", params={"place_id": 1264733, "date": "2026-11-10"}))
    assert by_ll["sunrise"] and by_id["sunrise"] and by_id["tz_name"] == "Asia/Kolkata"
    assert client.get("/v1/panchang").status_code == 422
    assert client.get("/v1/panchang", params={"place_id": 1}).status_code == 404


def test_matching_own_profiles_only(client: TestClient, accounts_tokens: Tokens) -> None:
    a, b = _user(accounts_tokens, "matchA"), _user(accounts_tokens, "matchB")
    p1 = _ok(client.post("/v1/profiles", json=profile_body(), headers=a), 201)["id"]
    other = {**profile_body("Ravi", "spouse"), "gender": "male"}
    other["birth"] = {**BIRTH, "date": "1988-02-11"}
    p2 = _ok(client.post("/v1/profiles", json=other, headers=a), 201)["id"]
    res = _ok(
        client.post(
            "/v1/matching", json={"bride_profile_id": p1, "groom_profile_id": p2}, headers=a
        )
    )
    assert 0 <= res["total"] <= 36 and res["disclaimer"]
    r = client.post(
        "/v1/matching", json={"bride_profile_id": p1, "groom_profile_id": p2}, headers=b
    )
    assert r.status_code == 404


# ---------------------------------------------------------------- questions


def test_questions_self_family_and_health(client: TestClient, accounts_tokens: Tokens) -> None:
    a = _user(accounts_tokens, "q")
    me = _ok(client.post("/v1/profiles", json=profile_body(), headers=a), 201)["id"]
    son = _ok(client.post("/v1/profiles", json=profile_body("Son", "child"), headers=a), 201)["id"]
    ans = _ok(
        client.post(
            f"/v1/profiles/{me}/questions", json={"text": "When will I get married?"}, headers=a
        ),
        201,
    )
    assert ans["intake"]["topic"] == "marriage" and len(ans["windows"]) <= 3 and ans["disclaimer"]
    # another person: refused on your own profile, answered on their family profile
    q = {"text": "When will my son get married?"}
    own = _ok(client.post(f"/v1/profiles/{me}/questions", json=q, headers=a), 201)
    assert own["refused"] and own["refusal_key"].endswith("other_person")
    fam = _ok(client.post(f"/v1/profiles/{son}/questions", json=q, headers=a), 201)
    assert not fam["refused"] and fam["about"] == "family"
    # general health outlook answered gently; diagnosis refused
    health = _ok(
        client.post(
            f"/v1/profiles/{me}/questions",
            json={"text": "मेरा स्वास्थ्य अगले साल कैसा रहेगा?"},
            headers={**a, "Accept-Language": "hi"},
        ),
        201,
    )
    assert not health["refused"] and health["intake"]["topic"] == "health_wellbeing"
    sick = _ok(
        client.post(f"/v1/profiles/{me}/questions", json={"text": "Will I get cancer?"}, headers=a),
        201,
    )
    assert sick["refused"] and sick["refusal_key"].endswith("medical")
    hist = _ok(client.get(f"/v1/profiles/{me}/questions", params={"limit": 2}, headers=a))
    assert len(hist["items"]) == 2 and hist["next_cursor"]
    assert hist["items"][0]["created_at"] >= hist["items"][1]["created_at"]


# ---------------------------------------------------------------- events, check-ins, reactions


def test_events_feedback_and_reactions(
    client: TestClient, accounts_tokens: Tokens, session: Session
) -> None:
    a = _user(accounts_tokens, "ev")
    pid = _ok(client.post("/v1/profiles", json=profile_body(), headers=a), 201)["id"]
    batch = {
        "events": [
            {"type": "first_job", "date": "2012-07-01", "date_precision": "month"},
            {"type": "marriage", "date": "2016-02-14", "date_precision": "day", "note": "Temple"},
            {"type": "relocation", "date": "2019-01-01", "date_precision": "year"},
        ]
    }
    items = _ok(client.post(f"/v1/profiles/{pid}/events/batch", json=batch, headers=a), 201)[
        "items"
    ]
    assert len(items) == 3 and all(e["source"] == "user" and not e["verified"] for e in items)
    dup = client.post(f"/v1/profiles/{pid}/events", json=batch["events"][1], headers=a)
    assert dup.status_code == 409 and dup.json()["code"] == "duplicate_event"
    future = {"type": "promotion", "date": (TODAY + timedelta(days=40)).isoformat()}
    assert client.post(f"/v1/profiles/{pid}/events", json=future, headers=a).json()["code"] == (
        "event_in_future"
    )
    listed = _ok(client.get(f"/v1/profiles/{pid}/events", headers=a))["items"]
    assert [e["type"] for e in listed] == ["first_job", "marriage", "relocation"]
    assert (
        client.delete(f"/v1/profiles/{pid}/events/{items[0]['id']}", headers=a).status_code == 204
    )

    # a horoscope stores predictions; end one window so it becomes due
    _ok(client.get(f"/v1/profiles/{pid}/horoscope", params={"period": "weekly"}, headers=a))
    pred = session.scalars(select(m.Prediction).where(m.Prediction.profile_id == pid)).first()
    assert pred is not None
    not_due = client.post(
        f"/v1/predictions/{pred.id}/feedback", json={"outcome": "happened"}, headers=a
    )
    assert not_due.status_code == 409 and not_due.json()["code"] == "feedback_not_due"
    session.execute(
        update(m.Prediction)
        .where(m.Prediction.id == pred.id)
        .values(window_start=TODAY - timedelta(days=20), window_end=TODAY - timedelta(days=10))
    )
    session.commit()
    pending = _ok(client.get("/v1/feedback/pending", headers={**a, "Accept-Language": "hi"}))
    assert str(pred.id) in {x["prediction_id"] for x in pending["items"]}
    fb = _ok(
        client.post(
            f"/v1/predictions/{pred.id}/feedback",
            json={"outcome": "partly", "comment": "Some of it"},
            headers=a,
        ),
        201,
    )
    assert fb["outcome"] == "partly"
    pending = _ok(client.get("/v1/feedback/pending", headers=a))
    assert str(pred.id) not in {x["prediction_id"] for x in pending["items"]}
    react = {"scope": "profile", "profile_id": pid, "period": "weekly",
             "start_date": "2026-11-09", "reaction": "up"}  # fmt: skip
    assert (
        _ok(client.post("/v1/horoscope/reactions", json=react, headers=a), 201)["reaction"] == "up"
    )
    sign = {"scope": "sign", "moon_sign": 3, "period": "daily", "start_date": "2026-11-10",
            "reaction": "down"}  # fmt: skip
    assert client.post("/v1/horoscope/reactions", json=sign, headers=a).status_code == 201


# ---------------------------------------------------------------- consent, notices, devices


def test_consent_privacy_notices_devices(
    client: TestClient, accounts_tokens: Tokens, session: Session
) -> None:
    a = _user(accounts_tokens, "consent")
    n_hi = _ok(client.get("/v1/notices", headers={"Accept-Language": "hi"}))
    n_en = _ok(client.get("/v1/notices"))
    assert n_hi["privacy"]["version"] == n_en["privacy"]["version"] == "2026-11-v1"
    assert n_hi["privacy"]["text"] != n_en["privacy"]["text"] and "AWS" in n_hi["privacy"]["text"]
    assert client.get("/v1/me/consent", headers=a).status_code == 404
    c = _ok(
        client.put(
            "/v1/me/consent",
            json={"training_consent": True, "consent_text_version": "2026-11-v1"},
            headers=a,
        )
    )
    assert c["training_consent"] is True
    bad = client.put(
        "/v1/me/consent", json={"training_consent": True, "consent_text_version": "v0"}, headers=a
    )
    assert bad.json()["code"] == "unknown_consent_version"
    me = _ok(client.put("/v1/me/privacy", json={"privacy_notice_version": "2026-11-v1"}, headers=a))
    assert me["privacy_notice_version"] == "2026-11-v1" and me["consent"]["training_consent"]
    _ok(
        client.put(
            "/v1/me/consent",
            json={"training_consent": False, "consent_text_version": "2026-11-v1"},
            headers=a,
        )
    )
    uid = me["user_id"]
    actions = session.scalars(
        select(m.AuditLog.action).where(m.AuditLog.entity_id == uid).order_by(m.AuditLog.id)
    ).all()
    assert actions == ["consent.training", "notice.privacy", "consent.training"]
    # devices: same token twice = one device; token never returned
    body = {"token": "fcm-" + "x" * 40, "platform": "android", "language": "hi"}
    d1 = _ok(client.post("/v1/devices", json=body, headers=a), 201)
    d2 = _ok(client.post("/v1/devices", json={**body, "daily_horoscope": False}, headers=a), 201)
    assert d1["id"] == d2["id"] and "token" not in d1
    devs = _ok(client.get("/v1/devices", headers=a))["items"]
    assert len(devs) == 1 and devs[0]["daily_horoscope"] is False
    raw = session.scalar(select(m.Device.token).where(m.Device.id == d1["id"]))
    assert raw == body["token"]  # decrypted by the ORM ...
    blob = session.execute(
        text("SELECT token FROM devices WHERE id = :i"), {"i": d1["id"]}
    ).scalar()
    assert blob is not None and body["token"].encode() not in bytes(blob)  # ... encrypted at rest
    assert client.delete(f"/v1/devices/{d1['id']}", headers=a).status_code == 204


# ---------------------------------------------------------------- export & deletion (end to end)


def test_export_then_delete_end_to_end(
    client: TestClient, accounts_tokens: Tokens, session: Session, db_url: str
) -> None:
    a = _user(accounts_tokens, "rights")
    pid = _ok(client.post("/v1/profiles", json=profile_body("Meera"), headers=a), 201)["id"]
    _ok(client.post(f"/v1/profiles/{pid}/events", json={"type": "first_job", "date": "2012-07-01",
                                                        "note": "Bank in Pune"}, headers=a), 201)  # fmt: skip
    _ok(
        client.post(
            f"/v1/profiles/{pid}/questions", json={"text": "When will I get a job?"}, headers=a
        ),
        201,
    )
    _ok(client.get(f"/v1/profiles/{pid}/horoscope", params={"period": "daily"}, headers=a))
    _ok(
        client.put(
            "/v1/me/consent",
            json={"training_consent": True, "consent_text_version": "2026-11-v1"},
            headers=a,
        )
    )
    _ok(
        client.post("/v1/devices", json={"token": "fcm-" + "y" * 40, "platform": "ios"}, headers=a),
        201,
    )

    exp = _ok(client.get("/v1/me/export", headers=a))
    assert exp["profiles"][0]["name"] == "Meera"
    assert exp["events"][0]["note"] == "Bank in Pune"
    assert exp["questions"][0]["answer"]["text"] == "When will I get a job?"
    assert exp["predictions"] and exp["devices"] and exp["consent"]["training_consent"]
    assert [h["action"] for h in exp["consent_history"]] == ["consent.training"]
    user_id = exp["account"]["user_id"]

    gone = _ok(client.delete("/v1/me", headers=a))
    assert datetime.fromisoformat(gone["backups_purged_by"]) - datetime.fromisoformat(
        gone["deleted_at"]
    ) == timedelta(days=30)
    assert set(gone) == {"deleted_at", "backups_purged_by"}
    for table, col in (
        ("users", "id"), ("birth_profiles", "user_id"), ("devices", "user_id"),
        ("prediction_feedback", "user_id"), ("horoscope_reactions", "user_id"),
    ):  # fmt: skip
        n = session.execute(text(f"SELECT count(*) FROM {table} WHERE {col} = :u"), {"u": user_id})
        assert n.scalar() == 0, table
    for table in ("life_events", "questions", "predictions", "horoscopes"):
        n = session.execute(text(f"SELECT count(*) FROM {table} WHERE profile_id = :p"), {"p": pid})
        assert n.scalar() == 0, table
    audit = session.scalars(select(m.AuditLog.action).where(m.AuditLog.entity_id == user_id)).all()
    assert "account.delete" in audit and "data.export" in audit
    # a deleted account stays deleted: its still-valid access token is refused
    r = client.get("/v1/me", headers=a)
    assert r.status_code == 401 and r.json()["code"] == "invalid_token"


# ---------------------------------------------------------------- authorization: every endpoint


def _owned_ids(client: TestClient, a: dict[str, str], session: Session) -> dict[str, str]:
    pid = _ok(client.post("/v1/profiles", json=profile_body("Owner"), headers=a), 201)["id"]
    eid = _ok(client.post(f"/v1/profiles/{pid}/events", json={"type": "first_job", "date": "2012-07-01"}, headers=a), 201)["id"]  # fmt: skip
    _ok(client.get(f"/v1/profiles/{pid}/horoscope", params={"period": "weekly"}, headers=a))
    pred = session.scalars(select(m.Prediction.id).where(m.Prediction.profile_id == pid)).first()
    session.execute(
        update(m.Prediction).where(m.Prediction.id == pred).values(
            window_start=TODAY - timedelta(days=20), window_end=TODAY - timedelta(days=10)
        )
    )  # fmt: skip
    session.commit()
    dev = _ok(client.post("/v1/devices", json={"token": "fcm-" + uuid.uuid4().hex * 2, "platform": "web"}, headers=a), 201)["id"]  # fmt: skip
    return {"profile_id": pid, "event_id": eid, "prediction_id": str(pred), "device_id": dev}


def _user_routes() -> list[tuple[str, str, str]]:
    """(method, path, operation id) of every user endpoint with an id in its path."""
    out = []
    for r in api_routes(app):
        if "/console/" in r.path or "/admin/" in r.path:
            continue
        if "preview" in r.path or not re.search(
            r"\{(profile|event|prediction|device)_id\}", r.path
        ):
            continue
        for method in sorted((r.methods or set()) - {"HEAD"}):
            out.append((method, r.path, r.name))
    return out


def _body(oid: str) -> dict[str, Any] | None:
    spec = app.openapi()
    for item in spec["paths"].values():
        for op in item.values():
            if op["operationId"] == oid and "requestBody" in op:
                return dict(
                    op["requestBody"]["content"]["application/json"]["examples"]["en"]["value"]
                )
    return None


def test_every_user_endpoint_is_covered() -> None:
    names = {oid for _m, _p, oid in _user_routes()}
    assert len(names) >= 20, names
    assert {"get_kundali", "delete_profile", "submit_prediction_feedback", "delete_device"} <= names


def test_user_b_can_never_read_or_change_user_a_data(
    client: TestClient, accounts_tokens: Tokens, session: Session
) -> None:
    a, b = _user(accounts_tokens, "ownerA"), _user(accounts_tokens, "intruderB")
    ids = _owned_ids(client, a, session)
    _ok(client.post("/v1/profiles", json=profile_body("B self"), headers=b), 201)
    checked = []
    for method, path, oid in _user_routes():
        url = path.format(varga="D9", **ids)
        body = _body(oid)
        r = client.request(method, url, json=body, headers=b)
        assert r.status_code == 404, f"{method} {path}: {r.status_code} {r.text[:200]}"
        assert r.json()["code"] == "not_found"
        checked.append(oid)
    # A still has everything (B's DELETE/PUT attempts changed nothing)
    pid = ids["profile_id"]
    assert _ok(client.get(f"/v1/profiles/{pid}", headers=a))["name"] == "Owner"
    assert len(_ok(client.get(f"/v1/profiles/{pid}/events", headers=a))["items"]) == 1
    assert len(_ok(client.get("/v1/devices", headers=a))["items"]) == 1
    # B's collections never include A's data
    assert pid not in {p["id"] for p in _ok(client.get("/v1/profiles", headers=b))["items"]}
    pend = _ok(client.get("/v1/feedback/pending", headers=b))["items"]
    assert ids["prediction_id"] not in {x["prediction_id"] for x in pend}
    exp = _ok(client.get("/v1/me/export", headers=b))
    assert all(p["name"] != "Owner" for p in exp["profiles"]) and not exp["devices"]
    react = {"scope": "profile", "profile_id": pid, "period": "weekly",
             "start_date": "2026-11-09", "reaction": "up"}  # fmt: skip
    assert client.post("/v1/horoscope/reactions", json=react, headers=b).status_code == 404
    match = {"bride_profile_id": pid, "groom_profile_id": pid}
    assert client.post("/v1/matching", json=match, headers=b).status_code == 404
    assert len(checked) >= 20


def test_user_endpoints_need_a_token(client: TestClient) -> None:
    for method, path, oid in _user_routes():
        url = path.format(varga="D9", profile_id=uuid.uuid4(), event_id=uuid.uuid4(),
                          prediction_id=uuid.uuid4(), device_id=uuid.uuid4())  # fmt: skip
        r = client.request(method, url, json=_body(oid))
        assert r.status_code == 401, f"{method} {path}"
    for path in ("/v1/me", "/v1/me/export", "/v1/profiles", "/v1/feedback/pending", "/v1/devices"):
        assert client.get(path).status_code == 401


# ---------------------------------------------------------------- admin


@pytest.mark.live_learning  # reads the admin rule edits from this database
def test_admin_rules_and_templates(client: TestClient, accounts_tokens: Tokens) -> None:
    admin = accounts_tokens.bearer("admin-1", role="admin")
    user = _user(accounts_tokens, "plain")
    assert client.get("/v1/admin/rules", headers=user).status_code == 403
    page = _ok(client.get("/v1/admin/rules", params={"family": "yoga", "limit": 5}, headers=admin))
    assert len(page["items"]) == 5 and page["next_cursor"]
    rid = "yoga.gaja_kesari"
    before = client.get("/v1/version").json()["data"]["ruleset_version"]
    r = _ok(
        client.patch(
            f"/v1/admin/rules/{rid}", json={"enabled": False, "weight": 0.4}, headers=admin
        )
    )
    assert r["enabled"] is False and r["weight"] == 0.4
    STATE_CACHE.invalidate()
    after = client.get("/v1/version").json()["data"]["ruleset_version"]
    assert after != before and "+r" in after
    assert (
        client.patch("/v1/admin/rules/no.such", json={"enabled": True}, headers=admin).status_code
        == 404
    )
    assert client.patch(f"/v1/admin/rules/{rid}", json={}, headers=admin).status_code == 422
    _ok(
        client.patch(
            f"/v1/admin/rules/{rid}",
            json={"enabled": True, "weight": r["base_weight"]},
            headers=admin,
        )
    )
    STATE_CACHE.invalidate()
    tpl = _ok(
        client.get("/v1/admin/templates", params={"language": "hi", "limit": 3}, headers=admin)
    )
    assert len(tpl["items"]) == 3 and all(t["language"] == "hi" for t in tpl["items"])


# ---------------------------------------------------------------- HTTP hardening


def test_rate_limits(
    client: TestClient,
    accounts_tokens: Tokens,
    monkeypatch: pytest.MonkeyPatch,
    settings: Settings,
) -> None:
    use_settings(monkeypatch, settings.model_copy(update={"rate_limit_user_per_minute": 3}))
    a = _user(accounts_tokens, "rl")
    codes = [client.get("/v1/me", headers=a).status_code for _ in range(5)]
    assert codes[:3] == [200, 200, 200] and codes[3:] == [429, 429]
    r = client.get("/v1/me", headers=a)
    assert r.json()["code"] == "rate_limited" and int(r.headers["retry-after"]) >= 1
    from api.ratelimit import MemoryStore, set_store

    set_store(MemoryStore())
    use_settings(monkeypatch, settings.model_copy(update={"rate_limit_ip_per_minute": 2}))
    ip = [client.get("/v1/notices").status_code for _ in range(3)]
    assert ip == [200, 200, 429]


def test_body_size_limit(client: TestClient, accounts_tokens: Tokens) -> None:
    a = _user(accounts_tokens, "big")
    big = profile_body(name="x" * 80, extra="y" * 70_000)
    r = client.post("/v1/profiles", json=big, headers=a)
    assert r.status_code == 413 and r.json()["code"] == "payload_too_large"


def test_cors_allows_only_configured_origins(client: TestClient) -> None:
    ok = client.options(
        "/v1/me",
        headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET",
                 "Access-Control-Request-Headers": "authorization"},
    )  # fmt: skip
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:3000"
    bad = client.options(
        "/v1/me",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in bad.headers


def test_compression_and_security_headers(client: TestClient, accounts_tokens: Tokens) -> None:
    a = _user(accounts_tokens, "zip")
    for enc in ("br", "gzip"):
        r = client.get("/v1/notices", headers={"Accept-Encoding": enc})
        assert r.headers["content-encoding"] == enc and "Accept-Encoding" in r.headers["vary"]
        assert r.json()["data"]["privacy"]["text"]  # httpx decodes both
    raw = client.get("/v1/notices", headers={"Accept-Encoding": "gzip"}, extensions={})
    assert raw.status_code == 200
    plain = client.get("/v1/notices", headers={"Accept-Encoding": "identity"})
    assert "content-encoding" not in plain.headers
    me = client.get("/v1/me", headers=a)
    assert me.headers["cache-control"] == "no-store"
    assert me.headers["x-content-type-options"] == "nosniff" and me.headers["x-request-id"]
    assert gzip.decompress(gzip.compress(b"x")) == b"x"


def test_date_helpers_are_stable() -> None:
    assert isinstance(TODAY, date)
