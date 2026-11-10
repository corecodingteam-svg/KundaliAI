"""PostgreSQL: migrations, encrypted columns, repositories, rule admin, Redis.

Needs a PostgreSQL server; uses KUNDALI_TEST_DATABASE_URL (an admin URL whose
user may CREATE DATABASE). Each test module gets its own throwaway database.
Skipped when no server is reachable (CI provides one).
"""

from __future__ import annotations

import os
import uuid
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from admin.rules_service import (
    current_overrides,
    list_rules,
    set_rule_enabled,
    set_rule_weight,
    sync_rules,
)
from db.models import AuditLog, BirthProfile, LifeEvent, RulesetVersion
from db.repositories import ChartRepo, ProfileRepo, UserRepo
from rules.findings import build_findings
from tests.rules.helpers import BASE

ADMIN_URL = os.environ.get(
    "KUNDALI_TEST_DATABASE_URL", "postgresql+psycopg://kundali:kundali@127.0.0.1:15432/postgres"
)
REDIS_URL = os.environ.get("KUNDALI_TEST_REDIS_URL", "redis://127.0.0.1:16379/15")


def _reachable() -> bool:
    try:
        with create_engine(ADMIN_URL).connect():
            return True
    except OperationalError:
        return False


pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(
        not _reachable(), reason="PostgreSQL not reachable (KUNDALI_TEST_DATABASE_URL)"
    ),
]
ALEMBIC_INI = os.path.join(os.path.dirname(__file__), "..", "..", "alembic.ini")


@pytest.fixture(scope="module")
def db_url() -> Iterator[str]:
    name = f"kundali_test_{uuid.uuid4().hex[:10]}"
    admin = create_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'CREATE DATABASE "{name}"'))
    url = make_url(ADMIN_URL).set(database=name).render_as_string(hide_password=False)
    command.upgrade(_alembic(url), "head")  # every test starts from a migrated schema
    try:
        yield url
    finally:
        with admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        admin.dispose()


def _alembic(url: str) -> Config:
    cfg = Config(ALEMBIC_INI)
    cfg.cmd_opts = type("Opts", (), {"x": [f"url={url}"]})()
    return cfg


def test_migrations_upgrade_downgrade_upgrade(db_url: str) -> None:
    cfg = _alembic(db_url)
    command.upgrade(cfg, "head")
    tables = set(inspect(create_engine(db_url)).get_table_names())
    expected = {
        "users", "birth_profiles", "computed_charts", "rules", "ruleset_versions", "templates",
        "horoscopes", "predictions", "life_events", "prediction_feedback", "model_versions",
        "devices", "review_notes", "audit_log",
    }  # fmt: skip
    assert expected <= tables
    command.downgrade(cfg, "base")
    assert set(inspect(create_engine(db_url)).get_table_names()) <= {"alembic_version"}
    command.upgrade(cfg, "head")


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


def test_encrypted_columns_are_not_plaintext(session: Session, db_url: str) -> None:
    user = UserRepo(session).get_or_create(f"uid-{uuid.uuid4()}")
    profile = ProfileRepo(session).create(
        user,
        relation="self",
        name="Asha Verma",
        birth_date="1990-05-15",
        birth_time="10:30:00",
        place_name="लखनऊ, Lucknow",
        latitude=26.8467,
        longitude=80.9462,
        tz_name="Asia/Kolkata",
    )
    session.add(
        LifeEvent(
            profile_id=profile.id,
            type="first_job",
            event_date=BASE.birth.local_date,
            note="Joined a bank",
        )
    )
    session.commit()

    with create_engine(db_url).connect() as raw:
        row = raw.execute(
            text(
                "SELECT name, birth_date, birth_time, place_name FROM birth_profiles WHERE id = :i"
            ),
            {"i": profile.id},
        ).one()
        note = raw.execute(
            text("SELECT note FROM life_events WHERE profile_id = :i"), {"i": profile.id}
        ).scalar_one()
    for blob, plain in zip(row, ("Asha Verma", "1990-05-15", "10:30:00", "लखनऊ"), strict=True):
        assert isinstance(blob, bytes | memoryview)
        assert plain.encode() not in bytes(blob)
    assert b"bank" not in bytes(note)

    session.expire_all()
    again = session.get(BirthProfile, profile.id)
    assert again is not None and again.name == "Asha Verma" and again.place_name == "लखनऊ, Lucknow"


def test_profile_scoping_and_chart_repo(session: Session) -> None:
    repo = ProfileRepo(session)
    alice = UserRepo(session).get_or_create(f"uid-{uuid.uuid4()}")
    bob = UserRepo(session).get_or_create(f"uid-{uuid.uuid4()}")
    p = repo.create(
        alice, relation="self", name="A", birth_date="2000-01-01", place_name="X",
        latitude=0, longitude=0, tz_name="UTC",
    )  # fmt: skip
    assert repo.get(bob, p.id) is None and repo.get(alice, p.id) is not None
    charts = ChartRepo(session)
    charts.put(p.id, "h1", "0.3.0", {"x": 1})
    charts.put(p.id, "h1", "0.3.0", {"x": 2})  # idempotent
    assert charts.get(p.id, "h1", "0.3.0") == {"x": 1}
    assert repo.delete(alice, p.id) and repo.get(alice, p.id) is None


def test_rule_admin_creates_versions_and_audit(session: Session) -> None:
    v0 = sync_rules(session, actor="test")
    assert v0.endswith("+r0") or "+r" in v0
    rows = list_rules(session, family="mahapurusha_yoga")
    base = {"yoga.ruchaka", "yoga.bhadra", "yoga.hamsa", "yoga.malavya", "yoga.sasa"}
    assert {r.id for r in rows} == base | {f"{b}_from_moon" for b in base}
    v1 = set_rule_weight(session, "yoga.sasa", 0.95, actor="admin@test")
    v2 = set_rule_enabled(session, "yoga.gaja_kesari", False, actor="admin@test")
    assert len({v0, v1, v2}) == 3
    assert session.query(RulesetVersion).filter_by(is_current=True).one().id == v2
    audit = session.query(AuditLog).filter_by(action="rule.update").order_by(AuditLog.id).all()
    assert [a.entity_id for a in audit[-2:]] == ["yoga.sasa", "yoga.gaja_kesari"]
    assert audit[-2].details["after"]["weight"] == 0.95
    assert sync_rules(session, actor="test") == v2  # no library change -> same version
    version, overrides = current_overrides(session)
    f = build_findings(BASE, overrides=overrides, ruleset_version=version, with_activation=False)
    assert f.ruleset_version == v2
    assert not any(r.rule_id == "yoga.gaja_kesari" for r in f.active)
    assert next(r.weight for r in f.active if r.rule_id == "yoga.sasa") == 0.95
    with pytest.raises(ValueError, match="0..1"):
        set_rule_weight(session, "yoga.sasa", 1.5, actor="admin@test")


def test_redis_chart_cache_live() -> None:
    redis = pytest.importorskip("redis")
    client = redis.Redis.from_url(REDIS_URL)
    try:
        client.ping()
    except redis.exceptions.ConnectionError:
        pytest.skip("Redis not reachable")
    from db.cache import ChartCache

    cache = ChartCache(client, ttl_seconds=30)
    cache.put(BASE)
    assert cache.get(BASE.birth, BASE.settings) == BASE
    client.flushdb()


# ---------------------------------------------------------------- Stage 6: horoscopes and predictions


def test_generic_horoscope_save_is_idempotent(session: Session) -> None:
    from datetime import date as d

    from db.repositories import HoroscopeRepo
    from horoscope.service import generic_horoscope, versions

    v = versions()
    h = generic_horoscope(5, "daily", d(2026, 11, 21), "hi", v)
    repo = HoroscopeRepo(session)
    assert repo.save(h) is True
    assert repo.save(h) is False  # same sign, period, language and versions
    session.flush()
    row = repo.find(
        sign=5, period="daily", start=h.start, language="hi",
        versions={"engine_version": v.engine_version, "scoring_version": v.scoring_version},
    )  # fmt: skip
    assert row is not None and row.payload["summary"] == h.summary
    other = h.model_copy(update={"versions": v.model_copy(update={"template_version": "x"})})
    assert repo.save(other) is True  # new versions → new row


def test_personal_predictions_saved_once(session: Session) -> None:
    from datetime import date as d

    from db.repositories import PredictionRepo
    from horoscope.service import personal_horoscope, versions

    user = UserRepo(session).get_or_create(f"uid-{uuid.uuid4()}")
    profile = ProfileRepo(session).create(
        user, relation="self", name="P", birth_date="1990-05-15", birth_time="10:30:00",
        place_name="Lucknow", latitude=26.8467, longitude=80.9462, tz_name="Asia/Kolkata",
    )  # fmt: skip
    session.flush()
    h = personal_horoscope(BASE, "monthly", d(2026, 11, 21), "en", versions(), str(profile.id))
    assert h.predictions
    repo = PredictionRepo(session)
    assert repo.save_from_horoscope(profile.id, h) == len(h.predictions)
    assert repo.save_from_horoscope(profile.id, h) == 0
    rows = repo.for_profile(profile.id)
    assert {r.id for r in rows} == {p.prediction_id for p in h.predictions}
    r0 = rows[0]
    assert r0.source == "horoscope" and r0.scoring_version == h.versions.scoring_version
    assert r0.rule_ids and r0.text_key.startswith("horoscope:prediction.")
