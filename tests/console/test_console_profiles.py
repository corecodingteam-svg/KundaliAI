"""Console profile history: auto-saved births private to each tester, shared
samples, no duplicates, pin/rename/delete, last used. Needs PostgreSQL
(KUNDALI_TEST_DATABASE_URL) like tests/db."""

from __future__ import annotations

import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from alembic import command
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from tests.db.test_database import ADMIN_URL, _alembic, _reachable
from tools.console import store

pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(not _reachable(), reason="PostgreSQL not reachable"),
]
BIRTH = {
    "date": "1990-08-15", "time": "22:30:00", "time_accuracy": "exact",
    "place": {"name": "Lucknow, Uttar Pradesh, India", "latitude": 26.8467,
              "longitude": 80.9462, "timezone": "Asia/Kolkata"},
}  # fmt: skip


@pytest.fixture(scope="module")
def url() -> Iterator[str]:
    name = f"kundali_profiles_{uuid.uuid4().hex[:10]}"
    admin = create_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
    with admin.connect() as c:
        c.execute(text(f'CREATE DATABASE "{name}"'))
    u = make_url(ADMIN_URL).set(database=name).render_as_string(hide_password=False)
    command.upgrade(_alembic(u), "head")
    try:
        yield u
    finally:
        with admin.connect() as c:
            c.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        admin.dispose()


def _mine(url: str, user: str) -> list[dict[str, Any]]:
    return [e for e in store.entries(url, user) if e["kind"] == "saved"]


def test_same_birth_is_saved_once_and_renamed_when_named(url: str) -> None:
    a = store.remember(url, "asha", "15/08/1990 10:30:00 PM · Lucknow", {**BIRTH, "name": ""})
    b = store.remember(url, "asha", "ignored auto label", {**BIRTH, "name": ""})
    assert a == b and len(_mine(url, "asha")) == 1
    store.remember(url, "asha", "Asha Verma", {**BIRTH, "name": "Asha Verma"})
    (row,) = _mine(url, "asha")
    assert row["label"] == "Asha Verma" and row["birth"]["name"] == "Asha Verma"
    other = {**BIRTH, "time": "22:31:00"}
    store.remember(url, "asha", "one minute later", other)
    assert len(_mine(url, "asha")) == 2


def test_each_tester_sees_only_their_own_plus_samples(url: str) -> None:
    store.ensure_samples(url)
    store.remember(url, "ravi", "Ravi's test", {**BIRTH, "date": "1980-01-01"})
    ravi = store.entries(url, "ravi")
    assert {e["label"] for e in ravi if e["kind"] == "saved"} == {"Ravi's test"}
    assert sum(e["kind"] == "sample" for e in ravi) == 9
    assert all(e["label"] != "Ravi's test" for e in store.entries(url, "asha"))
    # sharing the same birth does not merge two testers' rows
    store.remember(url, "ravi", "same as Asha", {**BIRTH, "name": ""})
    assert len(_mine(url, "ravi")) == 2


def test_samples_are_idempotent_and_protected(url: str) -> None:
    assert store.ensure_samples(url) == 0  # already added
    sample = next(e for e in store.entries(url, "asha") if e["kind"] == "sample")
    assert not store.delete_own(url, "asha", sample["id"])
    assert not store.rename(url, "asha", sample["id"], "mine now")
    assert not store.set_pinned(url, "asha", sample["id"], True)


def test_pin_rename_delete_and_order(url: str) -> None:
    e1 = store.remember(url, "meera", "first", {**BIRTH, "date": "2000-01-01"})
    e2 = store.remember(url, "meera", "second", {**BIRTH, "date": "2000-01-02"})
    assert [e["id"] for e in _mine(url, "meera")] == [e2, e1]  # most recent first
    assert store.set_pinned(url, "meera", e1, True)
    entries = store.entries(url, "meera")
    assert entries[0]["id"] == e1 and entries[0]["pinned"]
    assert entries[-1]["kind"] == "sample"  # samples after own profiles
    assert store.rename(url, "meera", e2, "Renamed")
    assert not store.rename(url, "asha", e2, "not yours")
    assert not store.delete_own(url, "asha", e2)
    assert store.clear_unpinned(url, "meera") == 1  # e2 only
    assert [e["id"] for e in _mine(url, "meera")] == [e1]


def test_last_used_is_restored(url: str) -> None:
    e1 = store.remember(url, "kiran", "old", {**BIRTH, "date": "1970-01-01"})
    e2 = store.remember(url, "kiran", "new", {**BIRTH, "date": "1971-01-01"})
    assert store.last_for(url, "kiran") == e2
    store.touch(url, "kiran", e1)
    assert store.last_for(url, "kiran") == e1
    assert store.last_for(url, "nobody") is None


def test_old_duplicate_profiles_do_not_break_the_list(url: str) -> None:
    """Profiles saved before the history columns (no fingerprint), including
    the same birth twice, are listed without a unique-key error."""
    import json

    from db.models import TestProfile
    from db.session import session_scope

    birth = {**BIRTH, "date": "1960-01-01"}
    with session_scope(url) as s:
        for label in ("old copy 1", "old copy 2"):
            s.add(TestProfile(label=label, inputs=json.dumps(birth), created_by="legacy"))
    first = {e["label"] for e in store.entries(url, "legacy") if e["kind"] == "saved"}
    assert first == {"old copy 1", "old copy 2"}  # both still visible
    assert store.entries(url, "legacy")  # second call: still no error
    store.remember(url, "legacy", "computed again", {**birth, "name": ""})
    assert len([e for e in store.entries(url, "legacy") if e["kind"] == "saved"]) == 2
