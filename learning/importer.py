"""Training data import from the owner's spreadsheet (and astrologer case
files in the same format): validation, then console test profiles + life
events. Used by scripts/import_training_data.py.

Format: tests/golden/training_import_template.csv, one row per event.
Validation is pure (no database); ``apply_plan`` writes through the
repository layer. Nothing here logs birth details.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date, time
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from learning.config import EVENT_TYPES, RODDEN_RATINGS, TIME_SOURCES, training_eligible

COLUMNS = (
    "person_ref",
    "date_of_birth",
    "time_of_birth",
    "place",
    "lat",
    "lng",
    "tz",
    "time_accuracy",
    "rodden_rating",
    "gender",
    "event_type",
    "event_date",
    "event_date_precision",
    "consent_training",
    "source",
)
OPTIONAL = {"time_of_birth", "lat", "lng", "tz", "rodden_rating", "gender"}
PERSON_FIELDS = (
    "date_of_birth",
    "time_of_birth",
    "place",
    "lat",
    "lng",
    "tz",
    "time_accuracy",
    "rodden_rating",
    "gender",
    "consent_training",
    "source",
)
SOURCES = ("friends_family", "astrologer_case", "beta_user", "other")
GENDERS = ("male", "female", "other", "undisclosed")
PERSON_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{1,63}$")
# Engine birth-time accuracy for each documented time source (ADR 0008 §3).
ACCURACY = {
    "birth_certificate": "exact",
    "hospital_record": "exact",
    "family_memory": "approx_15min",
    "estimate": "approx_1hr",
}
# Life-event source stored for each sheet source.
EVENT_SOURCE = {"friends_family": "import", "beta_user": "import",
                "astrologer_case": "astrologer", "other": "import"}  # fmt: skip
IMPORT_CONSENT_VERSION = "import-2026-11-v1"
MIN_BIRTH, MAX_BIRTH = date(1800, 1, 2), date(2399, 12, 30)


@dataclass(frozen=True)
class RowError:
    """One problem in one cell. ``code`` + ``args`` are translated through
    i18n keys ``import_error.<code>`` (the console shows them in Hindi too)."""

    row: int  # spreadsheet row number (header = row 1)
    column: str
    code: str
    args: tuple[tuple[str, str], ...] = ()

    def message(self, lang: str = "en") -> str:
        from content.i18n import t

        return t(f"import_error.{self.code}", lang, **dict(self.args))

    @property
    def problem(self) -> str:
        return self.message("en")

    def __str__(self) -> str:
        return f"row {self.row}, column {self.column}: {self.problem}"


@dataclass
class Event:
    row: int
    type: str
    when: date
    precision: str


@dataclass
class Person:
    ref: str
    first_row: int
    birth_date: date
    birth_time: time | None
    place: str
    lat: float
    lng: float
    tz: str
    time_source: str
    rodden: str | None
    gender: str
    consent: bool
    source: str
    events: list[Event] = field(default_factory=list)

    @property
    def eligible(self) -> tuple[bool, str]:
        return training_eligible(
            rodden_rating=self.rodden,
            birth_time_source=self.time_source,
            time_accuracy=ACCURACY[self.time_source] if self.birth_time else "unknown",
            has_time=self.birth_time is not None,
        )


@dataclass
class Plan:
    rows: int = 0
    errors: list[RowError] = field(default_factory=list)
    warnings: list[RowError] = field(default_factory=list)
    persons: dict[str, Person] = field(default_factory=dict)
    rows_without_consent: int = 0
    duplicate_rows: int = 0

    @property
    def error_rows(self) -> set[int]:
        return {e.row for e in self.errors}

    def consented(self) -> list[Person]:
        return [p for p in self.persons.values() if p.consent]

    def withdrawn(self) -> list[Person]:
        return [p for p in self.persons.values() if not p.consent]


Resolver = Callable[[str], tuple[float, float, str] | None]


def index_resolver() -> Resolver | None:
    """Top offline place-search hit -> (lat, lng, tz); None without the index."""
    from engine.geo import search_places

    def resolve(name: str) -> tuple[float, float, str] | None:
        hits = []
        for q in (name, name.split(",")[0].strip()):
            hits = search_places(q, lang="en", limit=1) or search_places(q, lang="hi", limit=1)
            if hits:
                break
        if not hits:
            return None
        h = hits[0]
        return h.latitude, h.longitude, h.timezone

    try:
        search_places("Delhi", lang="en", limit=1)
    except (FileNotFoundError, OSError):
        return None
    return resolve


def _date(text: str) -> date:
    return date.fromisoformat(text)


def _event_date(text: str, precision: str) -> date:
    """Day: YYYY-MM-DD; month: YYYY-MM (or a full date); year: YYYY (or more)."""
    if precision == "day":
        return date.fromisoformat(text)
    parts = text.split("-")
    if precision == "month":
        if len(parts) < 2:
            raise ValueError("expected YYYY-MM")
        return date(int(parts[0]), int(parts[1]), 1)
    return date(int(parts[0]), 1, 1)


def _key(d: date, precision: str) -> tuple[int, ...]:
    return {"day": (d.year, d.month, d.day), "month": (d.year, d.month)}.get(precision, (d.year,))


def parse(  # noqa: PLR0912, PLR0915 (one check per column reads best inline)
    text: str, today: date, resolve_place: Resolver | None = None
) -> Plan:
    """Validate every row; collect errors as (row, column, problem)."""
    plan = Plan()
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    header = [h.strip() for h in (reader.fieldnames or [])]
    missing = [c for c in COLUMNS if c not in header]
    extra = [c for c in header if c not in COLUMNS]
    for c in missing:
        plan.errors.append(RowError(1, c, "column_missing"))
    for c in extra:
        plan.errors.append(RowError(1, c, "unknown_column"))
    if missing:
        return plan
    seen_events: set[tuple[str, str, tuple[int, ...]]] = set()
    first_values: dict[str, tuple[int, dict[str, str]]] = {}
    for i, raw in enumerate(reader, start=2):
        plan.rows += 1
        r = {k.strip(): (v or "").strip() for k, v in raw.items() if k is not None}
        errs: list[RowError] = []

        def bad(
            col: str, code: str, row: int = i, out: list[RowError] = errs, **args: object
        ) -> None:
            out.append(RowError(row, col, code, tuple((k, str(v)) for k, v in args.items())))

        for c in COLUMNS:
            if c not in OPTIONAL and not r.get(c):
                bad(c, "required")
        ref = r.get("person_ref", "")
        if ref and (not PERSON_REF.match(ref) or not any(ch.isdigit() for ch in ref)):
            bad("person_ref", "person_ref")
        birth: date | None = None
        if r.get("date_of_birth"):
            try:
                birth = _date(r["date_of_birth"])
                if not MIN_BIRTH <= birth <= min(MAX_BIRTH, today):
                    bad("date_of_birth", "birth_range", min=MIN_BIRTH.isoformat())
                    birth = None
            except ValueError:
                bad("date_of_birth", "date_format")
        btime: time | None = None
        if r.get("time_of_birth"):
            try:
                btime = time.fromisoformat(r["time_of_birth"])
            except ValueError:
                bad("time_of_birth", "time_format")
        lat = lng = None
        tz = r.get("tz") or None
        given = [bool(r.get(c)) for c in ("lat", "lng", "tz")]
        if any(given) and not all(given):
            bad("lat", "latlng_together")
        elif all(given):
            try:
                lat = float(r["lat"])
                if not -90 <= lat <= 90:
                    raise ValueError
            except ValueError:
                bad("lat", "lat_range")
            try:
                lng = float(r["lng"])
                if not -180 <= lng <= 180:
                    raise ValueError
            except ValueError:
                bad("lng", "lng_range")
            try:
                ZoneInfo(tz or "")
            except (ZoneInfoNotFoundError, ValueError):
                bad("tz", "tz_unknown")
        elif r.get("place"):
            hit = resolve_place(r["place"]) if resolve_place else None
            if hit is None:
                bad("place", "place_not_found")
            else:
                lat, lng, tz = hit
        ta = r.get("time_accuracy", "")
        if ta and ta not in TIME_SOURCES:
            bad("time_accuracy", "one_of", values=", ".join(TIME_SOURCES))
        rod = r.get("rodden_rating") or None
        if rod and rod not in RODDEN_RATINGS:
            bad("rodden_rating", "one_of_or_empty", values=", ".join(RODDEN_RATINGS))
        gender = (r.get("gender") or "undisclosed").lower()
        if gender not in GENDERS:
            bad("gender", "one_of_or_empty", values=", ".join(GENDERS))
        et = r.get("event_type", "")
        if et and et not in EVENT_TYPES:
            bad("event_type", "event_type_unknown")
        prec = r.get("event_date_precision", "")
        if prec and prec not in ("day", "month", "year"):
            bad("event_date_precision", "one_of", values="day, month, year")
        when: date | None = None
        if r.get("event_date") and prec in ("day", "month", "year"):
            try:
                when = _event_date(r["event_date"], prec)
            except ValueError:
                fmt = {"day": "YYYY-MM-DD", "month": "YYYY-MM", "year": "YYYY"}[prec]
                bad("event_date", "event_date_format", format=fmt, precision=prec)
            if when is not None and _key(when, prec) > _key(today, prec):
                bad("event_date", "future")
                when = None
            if when is not None and birth is not None and _key(when, prec) < _key(birth, prec):
                bad("event_date", "before_birth")
                when = None
        consent = r.get("consent_training", "").lower()
        if consent and consent not in ("yes", "no"):
            bad("consent_training", "one_of", values="yes, no")
        src = r.get("source", "")
        if src and src not in SOURCES:
            bad("source", "one_of", values=", ".join(SOURCES))
        # Same person, same birth details on every row.
        if ref and not errs:
            person_vals = {c: r.get(c, "") for c in PERSON_FIELDS}
            first = first_values.setdefault(ref, (i, person_vals))
            for c in PERSON_FIELDS:
                if first[1][c] != person_vals[c]:
                    bad(c, "differs", first=first[0])
        if errs:
            plan.errors += errs
            continue
        assert birth is not None and when is not None and lat is not None  # noqa: S101
        assert lng is not None and tz is not None  # noqa: S101
        if consent == "no":
            plan.rows_without_consent += 1
        person = plan.persons.get(ref)
        if person is None:
            person = Person(
                ref=ref,
                first_row=i,
                birth_date=birth,
                birth_time=btime,
                place=r["place"],
                lat=lat,
                lng=lng,
                tz=tz,
                time_source=ta,
                rodden=rod,
                gender=gender,
                consent=consent == "yes",
                source=src,
            )
            plan.persons[ref] = person
        ek = (ref, et, _key(when, prec))
        if ek in seen_events:
            plan.duplicate_rows += 1
            plan.warnings.append(RowError(i, "event_date", "duplicate_event"))
            continue
        seen_events.add(ek)
        person.events.append(Event(i, et, when, prec))
    # A person with any invalid row is not imported at all (fix and re-run).
    bad_refs = {r.get("person_ref") for r in _rows_by_number(text) if r["_row"] in plan.error_rows}
    for ref in bad_refs:
        plan.persons.pop(ref or "", None)
    return plan


def _rows_by_number(text: str) -> Iterable[dict[str, Any]]:
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    for i, raw in enumerate(reader, start=2):
        yield {**{(k or "").strip(): (v or "").strip() for k, v in raw.items()}, "_row": i}


# ---------------------------------------------------------------- database


def uid_for(ref: str) -> str:
    """Internal user id for an imported person (the private id is hashed)."""
    from db.repositories import IMPORT_UID_PREFIX

    return IMPORT_UID_PREFIX + hashlib.sha256(ref.encode()).hexdigest()[:32]


def console_inputs(p: Person) -> dict[str, Any]:
    """Console test-profile inputs (BirthDetails fields + training block)."""
    return {
        "name": p.ref,
        "date": p.birth_date.isoformat(),
        "time": p.birth_time.isoformat() if p.birth_time else None,
        "time_accuracy": ACCURACY[p.time_source] if p.birth_time else "unknown",
        "place": {"name": p.place, "latitude": p.lat, "longitude": p.lng, "timezone": p.tz},
        "utc_offset": None,
        "training": {
            "gender": p.gender,
            "birth_time_source": p.time_source,
            "rodden_rating": p.rodden,
            "origin": p.source,
        },
    }


@dataclass
class Summary:
    people_created: int = 0
    people_existing: int = 0
    consent_withdrawn: int = 0
    events_created: int = 0
    events_existing: int = 0
    training_eligible: int = 0
    not_eligible: dict[str, int] = field(default_factory=dict)


def apply_plan(
    session: Any, plan: Plan, created_by: str, today: date, *, verified: bool = False
) -> Summary:
    """Create console test profiles, their birth profiles and events, and
    record training consent. Idempotent: re-importing the same sheet adds
    nothing. People whose rows say consent ``no`` are not imported; if they
    were imported before, their consent is withdrawn.

    ``verified``: the team has checked the sheet, so its events count at once
    (console import, owner decision 2026-11-15); the command line leaves them
    for a reviewer unless ``--verified`` is given."""
    from sqlalchemy import select

    from db.models import BirthProfile, TestProfile, User
    from db.repositories import ConsoleRepo, EventRepo, SubjectRepo, UserRepo

    out = Summary()
    users = UserRepo(session)
    for p in plan.withdrawn():
        u = session.scalar(select(User).where(User.firebase_uid == uid_for(p.ref)))
        if u is not None and u.training_consent:
            users.set_training_consent(u, False, IMPORT_CONSENT_VERSION)
            out.consent_withdrawn += 1
    for p in plan.consented():
        uid = uid_for(p.ref)
        existing = session.scalar(select(User).where(User.firebase_uid == uid))
        user = existing or users.get_or_create(uid)
        user.roles = ["import"]
        profile = session.scalar(select(BirthProfile).where(BirthProfile.user_id == user.id))
        if profile is None:
            inputs = console_inputs(p)
            profile = SubjectRepo(session).create_profile(user, label=p.ref, inputs=inputs)
            key = ConsoleRepo.birth_key(inputs)
            taken = session.scalar(
                select(TestProfile.id).where(
                    TestProfile.created_by == created_by, TestProfile.birth_key == key
                )
            )
            tp = TestProfile(
                label=p.ref,
                inputs=json.dumps(inputs, sort_keys=True),
                created_by=created_by,
                birth_profile_id=profile.id,
                birth_key=None if taken else key,  # one entry per birth in the tester's list
                source=p.source,
            )
            session.add(tp)
            out.people_created += 1
        else:
            out.people_existing += 1
        if not user.training_consent:
            users.set_training_consent(user, True, IMPORT_CONSENT_VERSION)
        ok, reason = p.eligible
        if ok:
            out.training_eligible += 1
        else:
            out.not_eligible[reason] = out.not_eligible.get(reason, 0) + 1
        events = EventRepo(session)
        for e in p.events:
            if events.duplicate(profile.id, e.type, e.when) is not None:
                out.events_existing += 1
                continue
            events.add(
                profile,
                today,
                type=e.type,
                event_date=e.when,
                date_precision=e.precision,
                note=None,
                source=EVENT_SOURCE[p.source],
                verified=verified,  # otherwise set by a reviewer in the console
            )
            out.events_created += 1
    session.flush()
    return out
