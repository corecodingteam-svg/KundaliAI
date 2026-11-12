"""Stage 7 against PostgreSQL: schema, life events, check-ins, reactions,
consent enforcement in the export, the importer, console/admin endpoints,
the learning.live switch and the weekly retraining job (shadow mode).

Needs KUNDALI_TEST_DATABASE_URL like tests/db (skipped without a server).
"""

from __future__ import annotations

import uuid
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from api.main import app
from api.settings import Settings
from db.models import Base, BirthProfile, HoroscopeReaction, Prediction, TestProfile, User
from db.repositories import ConsoleRepo, LearningRepo, TrainingRepo
from horoscope.periods import IST
from learning.live import STATE_CACHE
from tests.db.test_database import ADMIN_URL, _alembic, _reachable
from tests.settings_patch import use_settings

pytestmark = [
    pytest.mark.db,
    pytest.mark.live_learning,
    pytest.mark.skipif(
        not _reachable(), reason="PostgreSQL not reachable (KUNDALI_TEST_DATABASE_URL)"
    ),
]
ROOT = Path(__file__).resolve().parents[2]
TODAY = datetime.now(UTC).astimezone(IST).date()
TOKEN = "learning-test-token"
TESTER = {"X-Console-Token": TOKEN}
ADMIN = {"X-Dev-Role": "admin"}
BIRTH = {
    "date": "1990-05-15",
    "time": "10:30:00",
    "time_accuracy": "exact",
    "place": {
        "name": "Lucknow",
        "latitude": 26.8467,
        "longitude": 80.9462,
        "timezone": "Asia/Kolkata",
    },
    "utc_offset": None,
}


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    from alembic import command

    name = f"kundali_learning_{uuid.uuid4().hex[:10]}"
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
def session(db_url: str) -> Iterator[Session]:
    engine = create_engine(db_url)
    s = sessionmaker(bind=engine, expire_on_commit=False)()
    try:
        yield s
    finally:
        s.rollback()
        s.close()
        engine.dispose()


@pytest.fixture
def client(db_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    settings = Settings(env="dev", database_url=db_url, console_api_token=TOKEN)
    use_settings(monkeypatch, settings)
    STATE_CACHE.invalidate()
    yield TestClient(app)
    STATE_CACHE.invalidate()


def _subject(client: TestClient, db_url: str, label: str = "C0001", **time: Any) -> str:
    import zlib

    from db.session import session_scope

    # One distinct birth per subject (the console keeps one profile per birth):
    # same day and minute, seconds from the label.
    birth = {**BIRTH, "time": f"10:30:{zlib.crc32(label.encode()) % 60:02d}", "name": label}
    with session_scope(db_url) as s:
        tp = ConsoleRepo(s).save_profile(label, birth, "tester")
    r = client.post(f"/v1/console/subjects/{tp.id}", json=time, headers=TESTER)
    assert r.status_code == 201, r.text
    return str(r.json()["data"]["profile_id"])


# ---------------------------------------------------------------- schema


def test_models_match_migrations(db_url: str) -> None:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    engine.dispose()
    assert diff == []


# ---------------------------------------------------------------- events


def test_events_single_batch_and_validation(client: TestClient, db_url: str) -> None:
    pid = _subject(client, db_url, birth_time_source="birth_certificate")
    url = f"/v1/console/profiles/{pid}/events"
    ok = {"type": "first_job", "date": "2012-07-19", "date_precision": "month", "note": "bank"}
    r = client.post(url, json=ok, headers=TESTER)
    assert r.status_code == 201, r.text
    ev = r.json()["data"]
    assert ev["date"] == "2012-07-01" and ev["source"] == "astrologer" and not ev["verified"]
    assert client.post(url, json=ok, headers=TESTER).json()["code"] == "duplicate_event"
    future = {"type": "marriage", "date": (TODAY + timedelta(days=40)).isoformat()}
    r = client.post(url, json=future, headers={**TESTER, "Accept-Language": "hi"})
    assert r.status_code == 422 and r.json()["code"] == "event_in_future"
    assert r.json()["title"] == "घटना की तारीख़ भविष्य में है"
    before = {"type": "accident", "date": "1989-01-01", "date_precision": "year"}
    assert client.post(url, json=before, headers=TESTER).json()["code"] == "event_before_birth"
    same_year = {"type": "accident", "date": "1990-01-01", "date_precision": "year"}
    assert client.post(url, json=same_year, headers=TESTER).status_code == 201  # year precision
    # onboarding batch: 3-5, all or nothing
    good = [
        {"type": "marriage", "date": "2016-02-14"},
        {"type": "relocation", "date": "2019-01-01", "date_precision": "year"},
        {"type": "promotion", "date": "2021-04-01", "date_precision": "month"},
    ]
    assert client.post(url + "/batch", json={"events": good[:2]}, headers=TESTER).status_code == 422
    bad = [*good, {"type": "childbirth", "date": "1980-01-01"}]
    r = client.post(url + "/batch", json={"events": bad}, headers=TESTER)
    assert r.json()["code"] == "event_before_birth"
    assert len(client.get(url, headers=TESTER).json()["data"]["items"]) == 2  # nothing added
    r = client.post(url + "/batch", json={"events": good}, headers=TESTER)
    assert r.status_code == 201 and len(r.json()["data"]["items"]) == 3
    items = client.get(url, headers=TESTER).json()["data"]["items"]
    assert len(items) == 5
    eid = items[0]["id"]
    r = client.patch(f"{url}/{eid}", json={"verified": True}, headers=TESTER)
    assert r.json()["data"]["verified"] is True
    assert client.delete(f"{url}/{eid}", headers=TESTER).status_code == 204
    assert client.delete(f"{url}/{eid}", headers=TESTER).status_code == 404


def test_console_endpoints_need_tester_and_never_touch_app_users(
    client: TestClient, db_url: str
) -> None:
    from db.repositories import ProfileRepo, UserRepo
    from db.session import session_scope

    with session_scope(db_url) as s:
        user = UserRepo(s).get_or_create("firebase-real-user")
        p = ProfileRepo(s).create(
            user, relation="self", name="Real", birth_date="1990-01-01", birth_time="10:00:00",
            place_name="Pune", latitude=18.5, longitude=73.8, tz_name="Asia/Kolkata",
        )  # fmt: skip
        real = p.id
    assert client.get(f"/v1/console/profiles/{real}/events", headers=TESTER).status_code == 404
    assert client.get("/v1/console/subjects").status_code == 401
    assert client.get("/v1/admin/learning", headers=TESTER).status_code == 403


# ---------------------------------------------------------------- check-ins, reactions


def test_predictions_check_ins_and_reactions(client: TestClient, db_url: str) -> None:
    pid = _subject(client, db_url, "C0002", rodden_rating="AA")
    base = f"/v1/console/profiles/{pid}"
    past = (TODAY - timedelta(days=60)).isoformat()
    r = client.post(f"{base}/horoscope", json={"period": "monthly", "date": past}, headers=TESTER)
    assert r.status_code == 201, r.text
    stored = r.json()["data"]
    assert stored["stored"] == len(stored["predictions"]) == len(stored["horoscope"]["predictions"])
    again = client.post(
        f"{base}/horoscope", json={"period": "monthly", "date": past}, headers=TESTER
    )
    assert again.json()["data"]["stored"] == 0  # idempotent
    # a current-period prediction is not due yet
    r = client.post(
        f"{base}/horoscope", json={"period": "yearly", "date": TODAY.isoformat()}, headers=TESTER
    )
    upcoming = [p for p in r.json()["data"]["predictions"] if p["status"] == "upcoming"]
    if upcoming:
        r = client.post(
            f"/v1/console/predictions/{upcoming[0]['prediction_id']}/feedback",
            json={"outcome": "happened"}, headers=TESTER,
        )  # fmt: skip
        assert r.status_code == 409 and r.json()["code"] == "feedback_not_due"
    pending = client.get(f"{base}/feedback/pending", headers={**TESTER, "Accept-Language": "hi"})
    items = pending.json()["data"]["items"]
    assert items and all("के मामले में" in i["text"] for i in items)
    if not stored["predictions"]:
        pytest.skip("no prediction crossed the thresholds for this month")
    pred = stored["predictions"][0]["prediction_id"]
    url = f"/v1/console/predictions/{pred}/feedback"
    assert client.post(url, json={"outcome": "partly"}, headers=TESTER).status_code == 201
    r = client.post(url, json={"outcome": "happened", "comment": "x"}, headers=TESTER)
    assert r.json()["data"]["outcome"] == "happened"  # revised
    preds = client.get(f"{base}/predictions", headers=TESTER).json()["data"]["items"]
    mine = next(p for p in preds if p["prediction_id"] == pred)
    assert mine["status"] == "answered" and mine["outcome"] == "happened"
    assert mine["score"] is not None and mine["model_version"] == "none"
    with Session(create_engine(db_url)) as s:
        row = s.get(Prediction, uuid.UUID(pred))
        assert row is not None and row.contributions and row.kind in ("positive", "caution")
    # thumbs: engagement only
    month_start = date.fromisoformat(stored["horoscope"]["start"]).isoformat()
    body = {"scope": "profile", "profile_id": pid, "period": "monthly", "start_date": month_start,
            "reaction": "down"}  # fmt: skip
    assert client.post(f"{base}/reactions", json=body, headers=TESTER).status_code == 201
    body["reaction"] = "up"
    assert (
        client.post(f"{base}/reactions", json=body, headers=TESTER).json()["data"]["reaction"]
        == "up"
    )
    with Session(create_engine(db_url)) as s:
        assert len(s.scalars(select(HoroscopeReaction)).all()) == 1


# ---------------------------------------------------------------- consent + export


def test_consent_withdrawal_excludes_from_next_export(client: TestClient, db_url: str) -> None:
    pytest.importorskip("polars")
    from learning.pipeline import build_snapshot

    pid = _subject(client, db_url, "C0003", birth_time_source="hospital_record")
    url = f"/v1/console/profiles/{pid}/consent"
    assert client.get(url, headers=TESTER).status_code == 404  # never set
    bad = {"training_consent": True, "consent_text_version": "1999-v0"}
    assert client.put(url, json=bad, headers=TESTER).json()["code"] == "unknown_consent_version"
    on = {"training_consent": True, "consent_text_version": "2026-11-v1"}
    r = client.put(url, json=on, headers=TESTER)
    assert r.json()["data"]["training_consent"] is True and r.json()["data"]["updated_at"]
    client.post(f"/v1/console/profiles/{pid}/events", json={"type": "marriage", "date": "2015-03-03"}, headers=TESTER)  # fmt: skip

    def exported() -> int:
        with Session(create_engine(db_url)) as s:
            people = [p for p in TrainingRepo(s).consented() if str(p.profile.id) == pid]
            snap = build_snapshot(people, TODAY)
            return snap.persons.height

    assert exported() == 1
    client.put(url, json={**on, "training_consent": False}, headers=TESTER)
    assert exported() == 0  # the next run excludes the subject
    with Session(create_engine(db_url)) as s:
        assert all(str(p.profile.id) != pid for p in TrainingRepo(s).consented())
        audit = s.execute(
            text("select count(*) from audit_log where action = 'consent.training'")
        ).scalar()
        assert audit and audit >= 2


# ---------------------------------------------------------------- importer


def test_import_is_idempotent_and_withdraws(db_url: str) -> None:
    from db.session import session_scope
    from learning.importer import apply_plan, parse

    sheet = (ROOT / "tests" / "golden" / "training_import_template.csv").read_text(encoding="utf-8")
    plan = parse(sheet, TODAY)
    with session_scope(db_url) as s:
        first = apply_plan(s, plan, "importer", TODAY)
    assert (first.people_created, first.events_created, first.training_eligible) == (2, 5, 1)
    with session_scope(db_url) as s:
        second = apply_plan(s, plan, "importer", TODAY)
    assert (second.people_created, second.people_existing, second.events_created) == (0, 2, 0)
    with session_scope(db_url) as s:
        tps = [t for t in s.scalars(select(TestProfile)) if t.label in ("P0001", "P0002")]
        assert len(tps) == 2 and all(t.birth_profile_id for t in tps)
        bp = s.get(BirthProfile, next(t for t in tps if t.label == "P0001").birth_profile_id)
        assert (
            bp is not None
            and bp.rodden_rating == "AA"
            and bp.birth_time_source == "birth_certificate"
        )
        uids = [
            u.firebase_uid for u in s.scalars(select(User)) if u.firebase_uid.startswith("import:")
        ]
        assert uids and all("P0001" not in u for u in uids)  # private id hashed
    withdrawn = sheet.replace(",yes,beta_user", ",no,beta_user")
    with session_scope(db_url) as s:
        third = apply_plan(s, parse(withdrawn, TODAY), "importer", TODAY)
    assert third.consent_withdrawn == 1


# ---------------------------------------------------------------- learning.live switch


def test_admin_flag_switches_weights_and_model_version(client: TestClient, db_url: str) -> None:
    from horoscope.config import load_config

    cfg = load_config()
    tuned = {p: dict(fw) for p, fw in cfg.factor_weight.items()}
    for f in tuned["weekly"]:
        tuned["weekly"][f] = round(tuned["weekly"][f] * (1.3 if f == "transit_moon" else 0.7), 6)
    with Session(create_engine(db_url)) as s:
        repo = LearningRepo(s)
        repo.add_model(
            id="weights-test-shadow",
            name="weights",
            status="shadow",
            params={"factor_weight": tuned, "rule_weights": {}},
            promotable=False,
        )
        repo.add_model(id="weights-test-good", name="weights", status="shadow",
                       params={"factor_weight": tuned, "rule_weights": {"yoga.gaja_kesari": 0.7}},
                       promotable=True)  # fmt: skip
        s.commit()
    flag = client.get("/v1/admin/learning", headers=ADMIN).json()["data"]
    assert flag["live"] is False and flag["model_version"] == "none"
    r = client.put("/v1/admin/learning", json={"live": True}, headers=ADMIN)
    assert r.status_code == 409 and r.json()["code"] == "no_live_model"
    r = client.post("/v1/admin/models/weights-test-shadow/promote", headers=ADMIN)
    assert r.json()["code"] == "model_not_promotable"
    assert (
        client.post("/v1/admin/models/weights-test-good/promote", headers=ADMIN).json()["data"][
            "status"
        ]
        == "live"
    )

    body = {"birth": {k: v for k, v in BIRTH.items() if k != "time_accuracy"}, "period": "weekly",
            "date": "2026-11-10"}  # fmt: skip
    off = client.post("/v1/horoscope/preview", json=body, headers=TESTER).json()
    assert (
        off["meta"]["model_version"] == "none"
        and off["data"]["versions"]["model_version"] == "none"
    )
    r = client.put("/v1/admin/learning", json={"live": True}, headers=ADMIN)
    assert r.json()["data"] == {
        **r.json()["data"],
        "live": True,
        "model_version": "weights-test-good",
    }
    on = client.post("/v1/horoscope/preview", json=body, headers=TESTER).json()
    assert on["meta"]["model_version"] == "weights-test-good"
    assert on["data"]["versions"]["model_version"] == "weights-test-good"
    assert [a["score"] for a in on["data"]["areas"]] != [a["score"] for a in off["data"]["areas"]]
    assert client.get("/v1/version").json()["data"]["model_version"] == "weights-test-good"
    # the sky is the same: only weights changed
    assert on["data"]["events"] == off["data"]["events"]
    assert on["data"]["key_dates"] == off["data"]["key_dates"]
    client.put("/v1/admin/learning", json={"live": False}, headers=ADMIN)
    back = client.post("/v1/horoscope/preview", json=body, headers=TESTER).json()
    assert back["data"] == off["data"] and back["meta"]["model_version"] == "none"
    models = client.get("/v1/admin/models", headers=ADMIN).json()["data"]["items"]
    assert {m["id"]: m["status"] for m in models}["weights-test-good"] == "live"
    assert (
        client.post("/v1/admin/models/weights-test-good/retire", headers=ADMIN).status_code == 200
    )


# ---------------------------------------------------------------- weekly retraining


def test_weekly_retrain_end_to_end(client: TestClient, db_url: str, tmp_path: Path) -> None:
    pytest.importorskip("polars")
    from learning import synthetic as syn
    from learning.config import load_learning_config
    from learning.retrain import run_weekly
    from rules.findings import default_library

    try:
        import lightgbm  # noqa: F401
        import sklearn.linear_model  # noqa: F401

        timing = True
    except (ImportError, OSError):
        timing = False
    as_of = date(2026, 11, 1)
    charts = syn.people(200, 7)
    rid = syn.pick_rule(charts, "career_rise", default_library(), load_learning_config())
    ev = syn.plant_events(charts, "career_rise", rid, as_of, base_rate=0.004, lift=6.0, seed=7)
    fb = syn.plant_feedback(300, 7, ids=[c.training_id for c in charts])
    snap = syn.snapshot(charts, ev, as_of, fb)
    # a stored classical prediction gets the shadow model's score
    pid = _subject(client, db_url, "C0004")
    client.post(f"/v1/console/profiles/{pid}/horoscope",
                json={"period": "monthly", "date": (TODAY - timedelta(days=40)).isoformat()},
                headers=TESTER)  # fmt: skip
    with Session(create_engine(db_url)) as s:
        report = run_weekly(s, tmp_path, as_of, f"file://{tmp_path / 'mlruns'}", snap=snap,
                            with_timing=timing)  # fmt: skip
        s.commit()
    wid = report["model_versions"]["weights"]
    assert report["recommendation"] in ("promote", "keep_shadow", "insufficient_data")
    assert report["rule_weights"]["top_moves"]
    assert (
        (tmp_path / "reports" / "2026-11-01.md")
        .read_text(encoding="utf-8")
        .startswith("# Learning report")
    )
    assert any((tmp_path / "mlruns").rglob("meta.yaml"))  # logged to MLflow
    with Session(create_engine(db_url)) as s:
        row = LearningRepo(s).model(wid)
        assert row is not None and row.status == "shadow" and row.snapshot_hash == snap.content_hash
        assert row.mlflow_run_id
        assert LearningRepo(s).latest_run("retrain") is not None
    STATE_CACHE.invalidate()
    summary = client.get("/v1/console/learning", headers=TESTER).json()["data"]
    assert summary["shadow_model_version"] == wid and summary["live"] is False
    assert summary["model_version"] == "none"  # shadow never changes live results
    preds = client.get(f"/v1/console/profiles/{pid}/predictions", headers=TESTER).json()["data"][
        "items"
    ]
    assert all(p["shadow"] and p["shadow"]["model_version"] == wid for p in preds)
    rep = client.get("/v1/admin/reports/learning", headers=ADMIN).json()["data"]
    assert rep["model_version"] == wid and "data_quality" in rep["details"]
