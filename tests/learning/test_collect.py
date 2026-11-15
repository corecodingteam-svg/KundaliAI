"""Accuracy programme, Step 2: data collection.

Team quick entry and sheet import (count at once), participant invite links
(the public /p/<token> page, en + hi) and the review queue: pending
submissions are never used for training or backtests until approved;
rejected ones are deleted. Runs against a throwaway database.
"""

from __future__ import annotations

import datetime as dt
import logging
import re
import uuid
from collections.abc import Iterator
from functools import partial
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from api.i18n import t
from api.main import app
from api.routers import places
from api.settings import Settings
from db.models import LifeEvent, ParticipantInvite, TestProfile
from engine.geo import PlaceIndex, search_places
from tests.db.test_database import _reachable
from tests.learning.test_learning_db import BIRTH, TESTER, TODAY, TOKEN
from tests.settings_patch import use_settings

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests" / "fixtures" / "places_sample.jsonl.gz"
pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(not _reachable(), reason="PostgreSQL not reachable"),
]


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    from alembic import command
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url

    from tests.db.test_database import ADMIN_URL, _alembic

    name = f"kundali_collect_{uuid.uuid4().hex[:10]}"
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
    settings = Settings(env="dev", database_url=db_url, console_api_token=TOKEN,
                        participant_base_url="https://staging.example.test")  # fmt: skip
    use_settings(monkeypatch, settings)
    monkeypatch.setattr(places, "engine_search", partial(search_places, index=PlaceIndex(FIXTURE)))
    yield TestClient(app)


def _session(db_url: str) -> Any:
    from db.session import session_scope

    return session_scope(db_url)


def _invite(client: TestClient, tester: str, lang: str = "en", **extra: Any) -> dict[str, Any]:
    body = {"tester": tester, "label": "Cousin R", "source": "friends_family", "language": lang,
            **extra}  # fmt: skip
    r = client.post("/v1/console/invites", json=body, headers=TESTER)
    assert r.status_code == 201, r.text
    return dict(r.json()["data"])


def _path(invite: dict[str, Any]) -> str:
    url = str(invite["url"])
    assert url.startswith("https://staging.example.test/p/")
    return url.removeprefix("https://staging.example.test")


DETAILS = {
    "dob": "1990-05-15", "time_known": "yes", "tob": "10:30:00",
    "time_source": "birth_certificate", "place": "Lucknow", "gender": "female",
    "ev0_type": "marriage", "ev0_month": "2016-02", "ev0_day": "14",
    "ev1_type": "first_job", "ev1_month": "2013-07", "ev1_day": "",
    "ev2_type": "relocation", "ev2_month": "2018-09", "ev2_day": "",
}  # fmt: skip


def _submit(client: TestClient, path: str, lang: str = "en", **fields: str) -> Any:
    return client.post(path, data={"lang": lang, **DETAILS, **fields})


# ---------------------------------------------------------------- participant link


def test_participant_link_review_and_approval(  # noqa: PLR0915 (one flow)
    client: TestClient, db_url: str, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    inv = _invite(client, "alice")
    path = _path(inv)
    token = path.rsplit("/", 1)[1]
    assert inv["status"] == "open" and len(token) >= 30
    # the link opens a form: no outside resources, strict CSP, never cached
    r = client.get(path)
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]
    assert t("participant.title", "en") in r.text
    csp = r.headers["content-security-policy"]
    assert "default-src 'none'" in csp and "script-src" not in csp
    assert r.headers["cache-control"] == "no-store"
    assert (
        "<script" not in r.text
        and "http" not in r.text.split("</style>", 1)[1].split("<footer", 1)[0]
    )
    # step 1 errors are shown, values kept
    bad = _submit(client, path, dob="", ev0_month="2999-01")
    assert bad.status_code == 422
    assert t("participant.error.dob", "en") in bad.text
    assert t("participant.error.event_future", "en") in bad.text
    assert 'value="Lucknow"' in bad.text
    # step 2: check, choose among the four Lucknows, consent needed
    check = _submit(client, path, step="check")
    assert check.status_code == 200
    assert check.text.count('name="place_id"') == 4
    assert "Uttar Pradesh" in check.text and "Ontario" in check.text
    assert t("consent.training.v1", "en")[:40] in check.text
    no_consent = _submit(client, path, step="confirm", place_id="1264733", privacy="on")
    assert no_consent.status_code == 422
    assert t("participant.error.consent", "en") in no_consent.text
    back = _submit(client, path, step="edit")
    assert back.status_code == 200 and 'name="dob"' in back.text
    done = _submit(client, path, step="confirm", place_id="1264733", privacy="on", consent="on")
    assert done.status_code == 200, done.text
    assert t("participant.done.title", "en") in done.text
    # one-time: the link is closed now
    again = client.get(path)
    assert again.status_code == 404 and t("participant.closed.title", "en") in again.text
    assert _submit(client, path, step="confirm", place_id="1264733", privacy="on",
                   consent="on").status_code == 404  # fmt: skip
    # the token never reaches the logs
    server_logs = [r for r in caplog.records if not r.name.startswith("httpx")]
    assert server_logs and all(
        token not in r.getMessage() and token not in str(r.__dict__) for r in server_logs
    )  # the test client (httpx) logs its own URLs; the server never does
    # saved to alice's list, pending review; never used for training/backtests yet
    with _session(db_url) as s:
        inv_row = s.scalar(
            select(ParticipantInvite).where(ParticipantInvite.id == uuid.UUID(inv["id"]))
        )
        assert inv_row is not None and inv_row.used_at is not None
        assert token not in (inv_row.token_hash, inv_row.label)
        tp = s.get(TestProfile, inv_row.test_profile_id)
        assert tp is not None and tp.created_by == "alice"
        assert tp.review_status == "pending" and tp.source == "friends_family"
        from db.repositories import BacktestRepo, TrainingRepo

        assert tp.birth_profile_id not in {x.profile.id for x in TrainingRepo(s).consented()}
        assert all(c.profile.id != tp.birth_profile_id
                   for c in BacktestRepo(s).cases(["marriage"], TODAY))  # fmt: skip
        events = s.scalars(
            select(LifeEvent).where(LifeEvent.profile_id == tp.birth_profile_id)
        ).all()
        assert len(events) == 3 and not any(e.verified for e in events)
        assert {e.source for e in events} == {"user"}
        tp_id = tp.id
    # the review queue: only alice sees it
    queue = client.get("/v1/console/submissions", params={"tester": "alice"}, headers=TESTER)
    items = queue.json()["data"]["items"]
    assert [i["test_profile_id"] for i in items] == [str(tp_id)]
    sub = items[0]
    assert sub["birth"]["place"]["name"].startswith("Lucknow, Uttar Pradesh")
    assert sub["birth"]["time"] == "10:30:00" and sub["group"] == "documented"
    assert len(sub["events"]) == 3
    bob = client.get("/v1/console/submissions", params={"tester": "bob"}, headers=TESTER)
    assert bob.json()["data"]["items"] == []
    assert client.post(f"/v1/console/submissions/{tp_id}/approve", json={"tester": "bob"},
                       headers=TESTER).status_code == 404  # fmt: skip
    progress = client.get("/v1/console/collection", headers=TESTER).json()["data"]
    assert progress["pending_review"] == 1 and progress["people"] == 0
    # approve: events count now and are checked blind
    ok = client.post(f"/v1/console/submissions/{tp_id}/approve",
                     json={"tester": "alice", "years_before": 2}, headers=TESTER)  # fmt: skip
    assert ok.status_code == 200, ok.text
    out = ok.json()["data"]
    assert {c["event_type"] for c in out["checks"]} == {"marriage", "first_job", "relocation"}
    assert out["group"] == "documented"
    with _session(db_url) as s:
        assert all(e.verified for e in s.scalars(select(LifeEvent).where(
            LifeEvent.profile_id == uuid.UUID(out["profile_id"]))))  # fmt: skip
        assert s.get(TestProfile, tp_id).review_status == "approved"
    progress = client.get("/v1/console/collection", headers=TESTER).json()["data"]
    assert progress["pending_review"] == 0 and progress["people"] == 1
    assert progress["by_source"] == {"friends_family": 1}
    assert progress["by_group"]["documented"] == 1 and progress["people_consented"] == 1
    marriage = next(x for x in progress["topics"] if x["topic"] == "marriage")
    assert marriage["focus"] and marriage["events"] == 1 and marriage["people"] == 1
    assert progress["topics"][0]["topic"] == "marriage"  # the owner's first topics first
    assert progress["invites"]["used"] == 1


def test_participant_page_in_hindi_and_rejection(client: TestClient, db_url: str) -> None:
    inv = _invite(client, "carol", lang="hi")
    path = _path(inv)
    page = client.get(path)
    assert page.status_code == 200 and 'lang="hi"' in page.text
    assert t("participant.intro", "hi")[:30] in page.text
    assert t("life_event.marriage", "hi") in page.text
    assert client.get(path, params={"lang": "en"}).text.count(t("participant.next", "en")) == 1
    check = _submit(client, path, lang="hi", place="लखनऊ", step="check")
    assert check.status_code == 200 and check.text.count('name="place_id"') == 1
    done = _submit(client, path, lang="hi", place="लखनऊ", step="confirm", place_id="1264733",
                   privacy="on", consent="on")  # fmt: skip
    assert t("participant.done.title", "hi") in done.text
    items = client.get("/v1/console/submissions", params={"tester": "carol"},
                       headers=TESTER).json()["data"]["items"]  # fmt: skip
    tp_id = items[0]["test_profile_id"]
    gone = client.delete(f"/v1/console/submissions/{tp_id}", params={"tester": "carol"},
                         headers=TESTER)  # fmt: skip
    assert gone.status_code == 204
    with _session(db_url) as s:
        assert s.get(TestProfile, uuid.UUID(tp_id)) is None
        assert s.scalars(select(LifeEvent).where(
            LifeEvent.profile_id == uuid.UUID(items[0]["profile_id"]))).all() == []  # fmt: skip
    listed = client.get("/v1/console/invites", params={"tester": "carol"}, headers=TESTER)
    assert listed.json()["data"]["items"][0]["status"] == "used"
    assert listed.json()["data"]["items"][0]["url"] is None  # shown once only


def test_invite_revoke_expiry_and_roles(client: TestClient, db_url: str) -> None:
    inv = _invite(client, "dave")
    r = client.delete(f"/v1/console/invites/{inv['id']}", params={"tester": "erin"}, headers=TESTER)
    assert r.status_code == 404  # another tester's link
    r = client.delete(f"/v1/console/invites/{inv['id']}", params={"tester": "dave"}, headers=TESTER)
    assert r.status_code == 204
    assert client.get(_path(inv)).status_code == 404
    old = _invite(client, "dave")
    with _session(db_url) as s:
        row = s.get(ParticipantInvite, uuid.UUID(old["id"]))
        assert row is not None
        row.expires_at = dt.datetime.now(dt.UTC) - dt.timedelta(minutes=1)
    assert client.get(_path(old)).status_code == 404
    assert client.get("/p/not-a-real-token").status_code == 404
    statuses = [
        i["status"]
        for i in client.get(
            "/v1/console/invites", params={"tester": "dave"}, headers=TESTER
        ).json()["data"]["items"]
    ]
    assert sorted(statuses) == ["expired", "revoked"]
    # tester role only for the console endpoints; the page needs no sign-in
    assert client.post("/v1/console/invites", json={"tester": "x", "label": "y"}).status_code == 401
    assert client.get("/v1/console/collection").status_code == 401
    assert client.get("/v1/console/submissions", params={"tester": "x"}).status_code == 401


# ---------------------------------------------------------------- team entry


def test_quick_entry_counts_at_once_and_checks_blind(client: TestClient, db_url: str) -> None:
    body = {
        "tester": "frank", "label": "F0001",
        "birth": {**{k: v for k, v in BIRTH.items() if k != "name"}, "time": "06:42:00"},
        "gender": "male", "birth_time_source": "family_memory", "source": "astrologer_case",
        "training_consent": True,
        "events": [
            {"type": "marriage", "date": "2016-02-14", "date_precision": "day"},
            {"type": "job_change", "date": "2019-03-01", "date_precision": "month"},
            {"type": "divorce", "date": "2022-01-01", "date_precision": "month"},
            {"type": "promotion", "date": "2021-01-01", "date_precision": "year"},
            {"type": "first_job", "date": "1991-06-01", "date_precision": "month"},
        ],
    }  # fmt: skip
    r = client.post("/v1/console/people", json=body, headers={**TESTER, "Accept-Language": "hi"})
    assert r.status_code == 201, r.text
    out = r.json()["data"]
    assert out["created"] and out["events_added"] == 5 and out["group"] == "family_memory"
    assert {c["event_type"] for c in out["checks"]} == {"marriage", "job_change"}
    reasons = {x["type"]: x["reason"] for x in out["not_checked"]}
    assert reasons == {"divorce": "not_timeable", "promotion": "year_only",
                       "first_job": "too_early"}  # fmt: skip
    # the same birth again: same entry, no duplicate events
    again = client.post("/v1/console/people", json=body, headers=TESTER).json()["data"]
    assert not again["created"] and again["events_added"] == 0 and again["events_existing"] == 5
    assert again["test_profile_id"] == out["test_profile_id"]
    with _session(db_url) as s:
        tp = s.get(TestProfile, uuid.UUID(out["test_profile_id"]))
        assert tp is not None and tp.review_status is None and tp.source == "astrologer_case"
        events = s.scalars(select(LifeEvent).where(
            LifeEvent.profile_id == uuid.UUID(out["profile_id"]))).all()  # fmt: skip
        assert len(events) == 5 and all(e.verified for e in events)
        from db.repositories import TrainingRepo

        assert uuid.UUID(out["profile_id"]) in {x.profile.id for x in TrainingRepo(s).consented()}
    bad = client.post(
        "/v1/console/people",
        json={
            **body,
            "events": [{"type": "marriage", "date": "1980-01-01", "date_precision": "month"}],
        },
        headers=TESTER,
    )
    assert bad.status_code == 422 and bad.json()["code"] == "event_before_birth"


SHEET = """person_ref,date_of_birth,time_of_birth,place,lat,lng,tz,time_accuracy,rodden_rating,gender,event_type,event_date,event_date_precision,consent_training,source
P0101,1988-03-14,06:42,Mumbai,,,,birth_certificate,AA,female,marriage,2014-11-23,day,yes,friends_family
P0101,1988-03-14,06:42,Mumbai,,,,birth_certificate,AA,female,first_job,2010-07,month,yes,friends_family
P0102,1975-09-30,22:15,Nowhereville,,,,family_memory,B,male,job_change,2003-05,month,yes,beta_user
"""


def test_import_dry_run_errors_in_hindi_then_import(client: TestClient, db_url: str) -> None:
    body = {"tester": "gita", "csv": SHEET}
    dry = client.post("/v1/console/imports", json=body,
                      headers={**TESTER, "Accept-Language": "hi"}).json()["data"]  # fmt: skip
    assert dry["rows"] == 3 and dry["people"] == 1 and not dry["imported"]
    (err,) = dry["errors"]
    assert (err["row"], err["column"], err["code"]) == (4, "place", "place_not_found")
    assert err["message"] == t("import_error.place_not_found", "hi")
    blocked = client.post("/v1/console/imports", json={**body, "dry_run": False}, headers=TESTER)
    assert not blocked.json()["data"]["imported"]  # an error blocks the import
    done = client.post("/v1/console/imports",
                       json={**body, "dry_run": False, "skip_invalid": True},
                       headers=TESTER).json()["data"]  # fmt: skip
    assert done["imported"] and done["summary"]["people_created"] == 1
    assert done["summary"]["events_created"] == 2 and done["summary"]["training_eligible"] == 1
    with _session(db_url) as s:
        tp = s.scalar(select(TestProfile).where(TestProfile.created_by == "gita"))
        assert tp is not None and tp.source == "friends_family" and tp.birth_key
        events = s.scalars(
            select(LifeEvent).where(LifeEvent.profile_id == tp.birth_profile_id)
        ).all()
        assert len(events) == 2 and all(e.verified for e in events)  # team import counts at once
    progress = client.get("/v1/console/collection", headers=TESTER).json()["data"]
    assert progress["by_source"].get("friends_family", 0) >= 1


def test_template_and_text_in_page_are_escaped(client: TestClient) -> None:
    """Typed values are shown back escaped (no HTML injection)."""
    inv = _invite(client, "hari")
    r = _submit(client, _path(inv), place='<b>x</b>"', dob="")
    assert r.status_code == 422
    assert "<b>x</b>" not in r.text and "&lt;b&gt;x&lt;/b&gt;" in r.text
    assert re.search(r'value="&lt;b&gt;x&lt;/b&gt;&#34;"', r.text)
