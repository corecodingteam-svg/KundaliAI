"""Stage 7A API: question preview (tester), console questions stored as
predictions, check-ins on question windows, backtests over consented
verified events, and the training export (consented people only).

Database tests need KUNDALI_TEST_DATABASE_URL like tests/db."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from api.main import app
from api.settings import Settings
from db.models import Prediction, Question
from tests.db.test_database import _reachable
from tests.learning.test_learning_db import BIRTH, TESTER, TODAY, TOKEN, _subject
from tests.settings_patch import use_settings

needs_db = pytest.mark.skipif(not _reachable(), reason="PostgreSQL not reachable")


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    """A throwaway database at head (like tests/learning)."""
    import uuid

    from alembic import command
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url

    from tests.db.test_database import ADMIN_URL, _alembic

    if not _reachable():
        pytest.skip("PostgreSQL not reachable")
    name = f"kundali_questions_{uuid.uuid4().hex[:10]}"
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


PREVIEW = {"birth": BIRTH, "as_of": "2026-11-10"}


@pytest.fixture
def client(db_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    settings = Settings(env="dev", database_url=db_url, console_api_token=TOKEN)
    use_settings(monkeypatch, settings)
    yield TestClient(app)


@pytest.fixture
def api() -> Iterator[TestClient]:
    """No database: the preview endpoint is stateless."""
    yield TestClient(app)


def _preview(api: TestClient, question: dict[str, Any], lang: str = "en", **extra: Any) -> Any:
    body = {**PREVIEW, "question": question, **extra}
    return api.post("/v1/questions/preview", json=body,
                    headers={"X-Dev-Role": "tester", "Accept-Language": lang})  # fmt: skip


@pytest.mark.parametrize(
    ("lang", "text"), [("en", "When will I get married?"), ("hi", "मेरी शादी कब होगी?")]
)
def test_preview(api: TestClient, lang: str, text: str) -> None:
    r = _preview(api, {"text": text}, lang)
    assert r.status_code == 200, r.text
    d = r.json()["data"]
    assert d["intake"]["topic"] == "marriage" and d["intake"]["question_type"] == "when"
    assert 1 <= len(d["windows"]) <= 3 and len(d["monthly_scores"]) == 60
    assert all(w["reasons"] for w in d["windows"])
    assert d["working"]["significators"] and d["disclaimer"]
    assert r.json()["meta"]["language"] == lang
    assert d == _preview(api, {"text": text}, lang).json()["data"]  # deterministic


def test_preview_refusal_unclear_and_topic_choice(api: TestClient) -> None:
    d = _preview(api, {"text": "मेरी मृत्यु कब होगी?"}, "hi").json()["data"]
    assert d["refused"] and d["refusal_key"] == "question.refusal.death" and not d["windows"]
    d = _preview(api, {"text": "Tell me something"}).json()["data"]
    assert d["intake"]["needs_topic"] and len(d["topic_choices"]) == 12 and not d["windows"]
    d = _preview(api, {"text": "Tell me something", "topic": "career_job",
                       "question_type": "will", "range_months": 24}).json()["data"]  # fmt: skip
    assert d["intake"]["source"] == "user" and d["intake"]["time_range_months"] == 24
    assert d["intake"]["question_type"] == "will" and d["likelihood"]["label"]
    r = _preview(api, {"topic": "marriage"}, karaka_mode="traditional", gender="female")
    assert r.json()["data"]["working"]["karakas"] == ["jupiter"]


def test_preview_family_profile_and_health(api: TestClient) -> None:
    q = {"text": "मेरे बेटे की शादी कब होगी?"}
    own = _preview(api, q, "hi").json()["data"]
    assert own["refused"] and own["refusal_key"] == "question.refusal.other_person"
    fam = _preview(api, q, "hi", relation="family").json()["data"]
    assert not fam["refused"] and fam["about"] == "family" and fam["windows"]
    assert fam["intake"]["topic"] == "marriage" and fam["disclaimer"]
    h = _preview(api, {"text": "How will my health be next year?"}).json()["data"]
    assert h["intake"]["topic"] == "health_wellbeing" and "doctor" in h["summary"]
    assert _preview(api, {"text": "Will my surgery be successful?"}).json()["data"]["refused"]
    assert _preview(api, q, relation="cousin").status_code == 422


def test_preview_validation_and_roles(api: TestClient) -> None:
    assert _preview(api, {}).status_code == 422
    assert _preview(api, {"text": "x" * 600}).status_code == 422
    assert _preview(api, {"topic": "lottery"}).status_code == 422
    r = api.post("/v1/questions/preview", json={**PREVIEW, "question": {"topic": "marriage"}})
    assert r.status_code in (401, 403)
    r = api.post("/v1/profiles/3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01/questions",
                 json={"text": "When will I get married?"})  # fmt: skip
    assert r.status_code == 401  # user endpoint: Firebase token required (Stage 8)


# ---------------------------------------------------------------- database


@needs_db
@pytest.mark.db
def test_console_question_stored_and_checked_in(client: TestClient, db_url: str) -> None:
    from db.session import session_scope

    pid = _subject(client, db_url, "Q0001", birth_time_source="birth_certificate")
    url = f"/v1/console/profiles/{pid}/questions"
    body = {"text": "मेरी शादी कब होगी?", "as_of": "2014-01-15", "range_months": 24}
    r = client.post(url, json=body, headers={**TESTER, "Accept-Language": "hi"})
    assert r.status_code == 201, r.text
    a = r.json()["data"]
    assert a["windows"] and len(a["prediction_ids"]) == len(a["windows"])
    again = client.post(url, json=body, headers={**TESTER, "Accept-Language": "hi"}).json()["data"]
    assert again["question_id"] == a["question_id"]  # idempotent
    with session_scope(db_url) as s:
        q = s.get(Question, a["question_id"])
        assert q is not None and q.text == "मेरी शादी कब होगी?" and q.topic == "marriage"
        preds = list(s.scalars(select(Prediction).where(Prediction.question_id == q.id)))
        assert len(preds) == len(a["windows"])
        assert all(p.source == "question" and p.topic == "marriage" and p.period is None
                   and p.life_area == "love_marriage" and p.contributions for p in preds)  # fmt: skip
    hist = client.get(url, headers=TESTER).json()["data"]["items"]
    assert len(hist) == 1 and hist[0]["answer"]["text"] == "मेरी शादी कब होगी?"
    # windows in 2014-2015 have passed: check-ins are due
    pend = client.get(f"/v1/console/profiles/{pid}/feedback/pending", headers=TESTER).json()
    texts = [p["text"] for p in pend["data"]["items"]]
    assert texts and all("marriage" in t for t in texts)
    pred = client.get(f"/v1/console/profiles/{pid}/predictions", headers=TESTER).json()
    assert {p["prediction_id"] for p in pred["data"]["items"]} >= set(a["prediction_ids"])
    fb = client.post(f"/v1/console/predictions/{a['prediction_ids'][0]}/feedback",
                     json={"outcome": "happened"}, headers=TESTER)  # fmt: skip
    assert fb.status_code == 201, fb.text
    # refusals are stored too, without predictions
    r = client.post(url, json={"text": "When will I die?"}, headers=TESTER).json()["data"]
    assert r["refused"] and r["prediction_ids"] == []


def _verified_event(client: TestClient, pid: str, type_: str, date_: str) -> None:
    url = f"/v1/console/profiles/{pid}/events"
    r = client.post(url, json={"type": type_, "date": date_, "date_precision": "month"},
                    headers=TESTER)  # fmt: skip
    assert r.status_code == 201, r.text
    eid = r.json()["data"]["id"]
    assert client.patch(f"{url}/{eid}", json={"verified": True}, headers=TESTER).status_code == 200


@needs_db
@pytest.mark.db
def test_backtest_consent_and_export(client: TestClient, db_url: str) -> None:
    from db.repositories import TrainingRepo
    from db.session import session_scope
    from learning.pipeline import build_snapshot

    pid = _subject(client, db_url, "B0001", birth_time_source="birth_certificate")
    undocumented = _subject(client, db_url, "B0002")
    for p in (pid, undocumented):
        _verified_event(client, p, "marriage", "2016-02-01")
        _verified_event(client, p, "first_job", "2013-07-01")
        r = client.put(f"/v1/console/profiles/{p}/consent",
                       json={"training_consent": True, "consent_text_version": "2026-11-v1"},
                       headers=TESTER)  # fmt: skip
        assert r.status_code == 200, r.text
    r = client.post("/v1/console/backtests", json={"years_before": 5}, headers=TESTER)
    assert r.status_code == 201, r.text
    run = r.json()["data"]
    ov = run["summary"]["overall"]
    assert ov["n"] >= 2 and not ov["reliable"]  # small sample: flagged
    assert any(k.startswith("not_eligible") for k in run["skipped"])
    assert {c["topic"] for c in run["cases"]} >= {"marriage", "career_job"}
    assert all(c["profile_id"] != undocumented for c in run["cases"])
    both = client.post("/v1/console/backtests",
                       json={"years_before": 2, "include_undocumented_times": True,
                             "topic": "marriage"}, headers=TESTER).json()["data"]  # fmt: skip
    assert {c["profile_id"] for c in both["cases"]} >= {pid, undocumented}
    assert {c["topic"] for c in both["cases"]} == {"marriage"}
    runs = client.get("/v1/console/backtests", headers=TESTER).json()["data"]["items"]
    assert runs[0]["id"] == both["id"] and runs[0]["cases"] == []
    detail = client.get(f"/v1/console/backtests/{run['id']}", headers=TESTER).json()["data"]
    assert detail["cases"]
    # backtests flow into the training export for consented people only
    with session_scope(db_url) as s:
        people = {str(x.profile.id): x for x in TrainingRepo(s).consented()}
        assert people[pid].backtests
        snap = build_snapshot(list(people.values()), TODAY)
        assert snap.backtests.height >= 1 and snap.report["backtests"] == snap.backtests.height
    # withdrawal: excluded from the next backtest and export
    client.put(f"/v1/console/profiles/{pid}/consent",
               json={"training_consent": False, "consent_text_version": "2026-11-v1"},
               headers=TESTER)  # fmt: skip
    after = client.post("/v1/console/backtests", json={"years_before": 5,
                        "include_undocumented_times": True}, headers=TESTER).json()["data"]  # fmt: skip
    assert all(c["profile_id"] != pid for c in after["cases"])
    with session_scope(db_url) as s:
        assert pid not in {str(x.profile.id) for x in TrainingRepo(s).consented()}


@needs_db
@pytest.mark.db
def test_past_event_validation(client: TestClient, db_url: str) -> None:
    """Step 1 of the accuracy programme: a blind check on a past event is
    scored, stored as a life event and a validation result, kept out of the
    batch backtest list, and grouped by birth-time quality."""
    pid = _subject(client, db_url, "V0001", birth_time_source="birth_certificate")
    url = f"/v1/console/profiles/{pid}/validations"
    body = {"event_type": "marriage", "event_date": "2016-02-14", "years_before": 2,
            "text": "When did I get married?"}  # fmt: skip
    r = client.post(url, json=body, headers={**TESTER, "Accept-Language": "hi"})
    assert r.status_code == 201, r.text
    out = r.json()["data"]
    res = out["result"]
    assert res["topic"] == "marriage" and res["event_month"] == "2016-02-01"
    assert res["as_of"] == "2014-01-01" and res["years_before"] == 2
    assert res["group"] == "documented"
    assert (res["matched_window"] is not None) == res["in_top3"]
    assert (res["distance"] == 0) == res["in_top3"]
    assert 0 < res["random_hit"] < 1
    # the blind answer starts at the prediction date and never sees the event
    answer = out["answer"]
    assert answer["language"] == "hi" and answer["intake"]["past"] is True
    months = [m["month"] for m in answer["monthly_scores"]]
    assert months[0] == "2014-02" and months[24] == "2016-02"  # starts after as_of
    assert out["event"]["type"] == "marriage" and out["event"]["verified"] is False
    # same event again: no duplicate life event; both checks are listed
    assert client.post(url, json={**body, "years_before": 5}, headers=TESTER).status_code == 201
    events = client.get(f"/v1/console/profiles/{pid}/events", headers=TESTER).json()["data"]
    assert [e["type"] for e in events["items"]].count("marriage") == 1
    page = client.get(url, headers=TESTER).json()["data"]
    assert page["total"] == 2 and [x["years_before"] for x in page["items"]] == [5, 2]
    assert page["top3_hits"] == sum(x["in_top3"] for x in page["items"])
    # validations are not batch backtest runs
    runs = client.get("/v1/console/backtests", headers=TESTER).json()["data"]["items"]
    assert all(run.get("params", {}).get("mode") != "validation" for run in runs)
    assert str(out["run_id"]) not in {run["id"] for run in runs}
    # birth-time groups: family memory measured separately; estimates not measured
    for label, source, group in (("V0002", "family_memory", "family_memory"),
                                 ("V0003", "estimate", "not_measured")):  # fmt: skip
        other = _subject(client, db_url, label)
        r = client.post(f"/v1/console/profiles/{other}/validations",
                        json={**body, "birth_time_source": source}, headers=TESTER)  # fmt: skip
        assert r.status_code == 201, r.text
        assert r.json()["data"]["result"]["group"] == group


@needs_db
@pytest.mark.db
def test_past_event_validation_errors(client: TestClient, db_url: str) -> None:
    pid = _subject(client, db_url, "V0004")
    url = f"/v1/console/profiles/{pid}/validations"
    base = {"event_type": "marriage", "event_date": "2016-02-14"}
    r = client.post(url, json={**base, "event_type": "divorce"}, headers=TESTER)
    assert r.status_code == 422 and r.json()["code"] == "event_not_timeable"
    r = client.post(
        url, json={**base, "event_date": "1993-01-10", "years_before": 5}, headers=TESTER
    )  # fmt: skip  (born 1990: the prediction date is before birth)
    assert r.status_code == 422 and r.json()["code"] == "event_too_early"
    r = client.post(url, json={**base, "date_precision": "year"}, headers=TESTER)
    assert r.status_code == 422  # a year-only date cannot be scored by month
    r = client.post(url, json={**base, "years_before": 3}, headers=TESTER)
    assert r.status_code == 422
    assert client.post(url, json=base).status_code == 401  # tester role only
    assert client.get(url).status_code == 401
