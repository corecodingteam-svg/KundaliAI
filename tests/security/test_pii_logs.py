"""No personal data in logs or Sentry events (Stage 8, CLAUDE.md rule 9).

Runs a full request set with distinctive test birth data through the real
middleware and the JSON log pipeline (DEBUG level, the strictest), then
searches everything that was logged for the test values. Also checks the
structlog scrubber and the Sentry ``before_send`` scrubber directly.
Database part needs KUNDALI_TEST_DATABASE_URL like tests/db.
"""

from __future__ import annotations

import io
import json
import logging
import uuid
from collections.abc import Iterator
from functools import partial
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from api.main import app
from api.observability import configure_logging, scrub, scrub_text, sentry_before_send
from api.routers import places
from api.settings import Settings
from engine.geo import PlaceIndex, search_places
from tests.db.test_database import ADMIN_URL, _alembic, _reachable
from tests.security.account_tokens import Tokens, accounts_tokens  # noqa: F401 (fixture)
from tests.settings_patch import use_settings

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "places_sample.jsonl.gz"
NAME = "Zorvanthi Qelmarsh"
FAMILY = "Ilvenor Qelmarsh"
DATE, TIME = "1987-03-21", "04:47:00"
PLACE = "Pemberton Hollow"
LAT, LNG = 23.4567, 77.8912
NOTE = "Joined Vaskeloft Bank"
COMMENT = "Brimwater promotion happened"
QUESTION = "When will I marry Thessaly?"
# What must never appear in any log line.
NEEDLES = [NAME, FAMILY, "Zorvanthi", "Qelmarsh", DATE, "04:47", PLACE, "23.4567", "77.8912",
           NOTE, "Vaskeloft", COMMENT, "Brimwater", QUESTION, "Thessaly"]  # fmt: skip


def _birth() -> dict[str, Any]:
    return {
        "date": DATE,
        "time": TIME,
        "time_accuracy": "exact",
        "place": {"name": PLACE, "latitude": LAT, "longitude": LNG, "timezone": "Asia/Kolkata"},
    }


@pytest.fixture
def logs() -> Iterator[io.StringIO]:
    buf = io.StringIO()
    configure_logging("DEBUG", json_logs=True, stream=buf)
    yield buf
    configure_logging("WARNING", json_logs=True, stream=io.StringIO())
    logging.getLogger().handlers = [
        h for h in logging.getLogger().handlers if not getattr(h, "_kundali", False)
    ]


def _assert_clean(output: str, extra: list[str] | None = None) -> None:
    assert output.strip(), "nothing was logged: the test would prove nothing"
    for needle in NEEDLES + (extra or []):
        assert needle not in output, f"PII found in logs: {needle!r}"


# ---------------------------------------------------------------- unit: scrubbers


def test_scrub_masks_sensitive_keys_and_patterns() -> None:
    event = {
        "event": f"profile {NAME} born {DATE} {TIME[:5]} at {LAT}",
        "name": NAME,
        "birth": {"date": DATE, "place": {"name": PLACE, "latitude": LAT}},
        "authorization": "Bearer eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJ4In0.sig",
        "headers": {"x-console-token": "secret"},
        "items": [{"note": NOTE}, {"comment": COMMENT}],
        "status": 200,
        "route": "/v1/profiles/{profile_id}",
    }
    out = json.dumps(scrub(event))
    for needle in [DATE, "04:47", PLACE, "23.4567", NOTE, COMMENT, "eyJhbGci", "secret"]:
        assert needle not in out
    assert scrub(event)["status"] == 200 and scrub(event)["route"] == "/v1/profiles/{profile_id}"
    assert "[email]" in scrub_text("mail asha.verma@example.com now")
    assert "[jwt]" in scrub_text("token eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJ4In0.abc")


def test_sentry_before_send_scrubs_everything() -> None:
    event = {
        "request": {
            "url": f"https://api/v1/panchang?lat={LAT}&lng={LNG}",
            "query_string": f"lat={LAT}",
            "data": {"name": NAME, "birth": _birth()},
            "cookies": {"session": "abc"},
            "headers": {"Authorization": "Bearer xyz.abc.def", "Accept-Language": "hi"},
        },
        "user": {"id": "uid-123", "email": "a@b.c", "ip_address": "1.2.3.4"},
        "exception": {
            "values": [
                {
                    "type": "ValueError",
                    "value": f"bad birth {DATE} at {LAT}",
                    "stacktrace": {"frames": [{"function": "f", "vars": {"name": NAME}}]},
                }
            ]
        },
        "breadcrumbs": {"values": [{"message": f"saved {DATE}", "data": {"note": NOTE}}]},
        "extra": {"profile": {"name": NAME, "note": NOTE}},
        "contexts": {"birth": {"place": PLACE}},
    }
    out = sentry_before_send(event)
    assert out is not None
    dump = json.dumps(out)
    _assert_clean(dump, extra=["uid-123", "a@b.c", "1.2.3.4", "xyz.abc.def", "abc"])
    assert out["request"]["headers"] == {"Accept-Language": "hi"}
    assert out["exception"]["values"][0]["type"] == "ValueError"


def test_logging_pipeline_scrubs_stdlib_records(logs: io.StringIO) -> None:
    logging.getLogger("some.library").warning(
        "failed for %s on %s", NAME, DATE, extra={"birth_date": DATE, "note": NOTE}
    )
    logging.getLogger("sqlalchemy.engine").info("INSERT ... (%s, %s)", LAT, LNG)
    out = logs.getvalue()
    _assert_clean(out)
    line = json.loads(out.strip().splitlines()[-1])
    assert line["level"] == "warning" and line["logger"] == "some.library"


# ---------------------------------------------------------------- end to end


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    if not _reachable():
        pytest.skip("PostgreSQL not reachable (KUNDALI_TEST_DATABASE_URL)")
    from alembic import command

    name = f"kundali_pii_{uuid.uuid4().hex[:10]}"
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


@pytest.mark.db
def test_full_request_set_logs_no_pii(
    db_url: str,
    logs: io.StringIO,
    accounts_tokens: Tokens,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    use_settings(monkeypatch, Settings(env="dev", database_url=db_url, log_level="DEBUG"))
    monkeypatch.setattr(places, "engine_search", partial(search_places, index=PlaceIndex(FIXTURE)))
    accounts_tokens.db_url = db_url
    token = accounts_tokens.make("pii-user")
    h = {"Authorization": f"Bearer {token}", "Accept-Encoding": "gzip"}
    with TestClient(app, raise_server_exceptions=False) as c:  # runs the lifespan too
        configure_logging("DEBUG", json_logs=True, stream=logs)  # lifespan reconfigured it
        body = {"name": NAME, "relation": "self", "gender": "female", "birth": _birth()}
        pid = c.post("/v1/profiles", json=body, headers=h).json()["data"]["id"]
        fam = {**body, "name": FAMILY, "relation": "child"}
        fid = c.post("/v1/profiles", json=fam, headers=h).json()["data"]["id"]
        c.put(f"/v1/profiles/{pid}", json=body, headers=h)
        for path in ("kundali", "charts/D9", "charts/D9/image", "dasha", "dasha/current",
                     "findings", "yogas", "doshas", "ashtakavarga", "transits", "horoscope",
                     "events", "questions"):  # fmt: skip
            c.get(f"/v1/profiles/{pid}/{path}", headers=h)
        c.post(f"/v1/profiles/{pid}/events",
               json={"type": "first_job", "date": "2010-06-01", "note": NOTE}, headers=h)  # fmt: skip
        c.post(f"/v1/profiles/{pid}/questions", json={"text": QUESTION}, headers=h)
        c.post(f"/v1/profiles/{fid}/questions", json={"text": "When will my son marry?"}, headers=h)
        c.post("/v1/matching", json={"bride_profile_id": pid, "groom_profile_id": fid}, headers=h)
        c.get("/v1/panchang", params={"lat": LAT, "lng": LNG, "date": "2026-11-10"})
        c.get("/v1/places/search", params={"q": PLACE}, headers=h)
        c.put(
            "/v1/me/consent",
            json={"training_consent": True, "consent_text_version": "2026-11-v1"},
            headers=h,
        )
        c.post("/v1/devices", json={"token": "fcm-" + "z" * 40, "platform": "ios"}, headers=h)
        # error paths: validation errors echo nothing, bad tokens are not logged
        bad = {**body, "birth": {**_birth(), "date": "31-02-1987"}}
        c.post("/v1/profiles", json=bad, headers=h)
        c.post("/v1/profiles", json={**body, "birth": {**_birth(), "place": {**_birth()["place"], "timezone": "Nowhere/Zone"}}}, headers=h)  # fmt: skip
        c.get(
            "/v1/me", headers={"Authorization": f"Bearer {accounts_tokens.make('x', forged=True)}"}
        )
        c.get("/v1/me/export", headers=h)
        c.delete("/v1/me", headers=h)
    out = logs.getvalue()
    _assert_clean(out, extra=[token, token[:40], "fcm-zzzz", "pii-user"])
    lines = [json.loads(x) for x in out.splitlines() if x.startswith("{")]
    requests = [x for x in lines if x.get("event") == "request"]
    assert len(requests) >= 25 and all("{" in x["route"] or x["route"] == "unmatched"
                                       or x["route"].startswith("/v1/") for x in requests)  # fmt: skip
    assert all("?" not in x["route"] for x in requests)
