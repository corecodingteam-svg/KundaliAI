"""Repository layer: all SQL lives here (API routers and services never write SQL).

Repositories take a ``Session`` and never commit; callers own the transaction
(``db.session.session_scope``).
"""

from __future__ import annotations

import hashlib
import json
import uuid
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from db.models import (
    AppFlag,
    AuditLog,
    BacktestResult,
    BacktestRun,
    BirthProfile,
    ComputedChart,
    Device,
    GoldenRun,
    Horoscope,
    HoroscopeReaction,
    LifeEvent,
    ModelVersion,
    ParticipantInvite,
    Prediction,
    PredictionFeedback,
    Question,
    ReviewItem,
    ReviewNote,
    Rule,
    RulesetVersion,
    TestProfile,
    TrainingRun,
    User,
)


class AuditRepo:
    """Append-only audit log. Never put personal data in ``details``."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def record(
        self, actor: str, action: str, entity_type: str, entity_id: str, details: dict[str, Any]
    ) -> AuditLog:
        entry = AuditLog(
            actor=actor,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
        )
        self.s.add(entry)
        self.s.flush()
        return entry

    def recent(self, limit: int = 50) -> list[AuditLog]:
        return list(self.s.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)))


class UserRepo:
    """Users keyed by Firebase uid."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def get_or_create(self, firebase_uid: str, language: str = "en") -> User:
        """The user for a uid; created atomically on first use (an app sends
        several requests at once on first launch). Retries when a concurrent
        account deletion removes the row between the insert and the read."""
        for _ in range(3):
            user = self.s.scalar(select(User).where(User.firebase_uid == firebase_uid))
            if user is not None:
                return user
            self.s.execute(
                pg_insert(User)
                .values(
                    id=uuid.uuid4(), firebase_uid=firebase_uid, language=language, roles=["user"]
                )
                .on_conflict_do_nothing(index_elements=["firebase_uid"])
            )
        raise RuntimeError("user row could not be created (concurrent deletion)")

    def set_training_consent(self, user: User, granted: bool, text_version: str) -> User:
        user.training_consent = granted
        user.training_consent_version = text_version
        user.training_consent_at = datetime.now(UTC)
        self.s.flush()
        return user


class ProfileRepo:
    """Birth profiles, always scoped to their owner."""

    MAX_PER_USER = 20

    def __init__(self, session: Session) -> None:
        self.s = session

    def create(self, user: User, **fields: Any) -> BirthProfile:
        count = len(self.list_for(user))
        if count >= self.MAX_PER_USER:
            raise ValueError(f"profile limit reached ({self.MAX_PER_USER})")
        profile = BirthProfile(user_id=user.id, **fields)
        self.s.add(profile)
        self.s.flush()
        return profile

    def get(self, user: User, profile_id: uuid.UUID) -> BirthProfile | None:
        return self.s.scalar(
            select(BirthProfile).where(
                BirthProfile.id == profile_id, BirthProfile.user_id == user.id
            )
        )

    def list_for(self, user: User) -> list[BirthProfile]:
        return list(
            self.s.scalars(
                select(BirthProfile)
                .where(BirthProfile.user_id == user.id)
                .order_by(BirthProfile.created_at)
            )
        )

    def delete(self, user: User, profile_id: uuid.UUID) -> bool:
        profile = self.get(user, profile_id)
        if profile is None:
            return False
        self.s.delete(profile)
        self.s.flush()
        return True


class ChartRepo:
    """Computed chart payloads (durable cache behind Redis)."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def get(
        self, profile_id: uuid.UUID, settings_hash: str, engine_version: str
    ) -> dict[str, Any] | None:
        row = self.s.scalar(
            select(ComputedChart).where(
                ComputedChart.profile_id == profile_id,
                ComputedChart.settings_hash == settings_hash,
                ComputedChart.engine_version == engine_version,
            )
        )
        return None if row is None else row.payload

    def put(
        self,
        profile_id: uuid.UUID,
        settings_hash: str,
        engine_version: str,
        payload: dict[str, Any],
    ) -> None:
        if self.get(profile_id, settings_hash, engine_version) is None:
            self.s.add(
                ComputedChart(
                    profile_id=profile_id,
                    settings_hash=settings_hash,
                    engine_version=engine_version,
                    payload=payload,
                )
            )
            self.s.flush()


@dataclass(frozen=True)
class LibraryRule:
    """What the rule library contributes to the rules table."""

    id: str
    family: str
    yaml_source: str
    base_weight: float
    version: str


class RuleRepo:
    """Rules, their admin overrides, and immutable ruleset versions."""

    def __init__(self, session: Session) -> None:
        self.s = session

    # -- versions -----------------------------------------------------------------

    def current_version(self) -> RulesetVersion | None:
        return self.s.scalar(select(RulesetVersion).where(RulesetVersion.is_current.is_(True)))

    def _snapshot(self) -> dict[str, Any]:
        return {
            r.id: {"enabled": r.enabled, "weight": r.current_weight, "version": r.version}
            for r in self.s.scalars(select(Rule).order_by(Rule.id))
        }

    def _new_version(self, library_version: str, actor: str, note: str) -> RulesetVersion:
        current = self.current_version()
        n = 0 if current is None else int(current.id.rsplit("+r", 1)[1]) + 1
        version = RulesetVersion(
            id=f"{library_version}+r{n}",
            parent_id=current.id if current else None,
            created_by=actor,
            note=note,
            snapshot=self._snapshot(),
            is_current=True,
        )
        if current is not None:
            self.s.execute(update(RulesetVersion).values(is_current=False))
        self.s.add(version)
        self.s.flush()
        return version

    # -- library sync -------------------------------------------------------------

    def sync_library(
        self, rules: list[LibraryRule], library_version: str, actor: str
    ) -> RulesetVersion:
        """Upsert rules from YAML, keeping admin enable flags and weights for
        rules whose version is unchanged. Creates a ruleset version if anything changed."""
        existing = {r.id: r for r in self.s.scalars(select(Rule))}
        changed = False
        for lr in rules:
            row = existing.get(lr.id)
            if row is None:
                self.s.add(
                    Rule(
                        id=lr.id,
                        family=lr.family,
                        yaml_source=lr.yaml_source,
                        base_weight=lr.base_weight,
                        current_weight=lr.base_weight,
                        enabled=True,
                        version=lr.version,
                    )
                )
                changed = True
            elif row.version != lr.version or row.yaml_source != lr.yaml_source:
                row.family, row.yaml_source, row.version = lr.family, lr.yaml_source, lr.version
                row.base_weight = row.current_weight = lr.base_weight
                changed = True
        for rid in set(existing) - {lr.id for lr in rules}:
            self.s.delete(existing[rid])
            changed = True
        self.s.flush()
        current = self.current_version()
        if changed or current is None or not current.id.startswith(f"{library_version}+"):
            version = self._new_version(library_version, actor, "library sync")
            AuditRepo(self.s).record(
                actor, "ruleset.sync", "ruleset", version.id, {"rules": len(rules)}
            )
            return version
        return current

    # -- admin --------------------------------------------------------------------

    def list(self, family: str | None = None) -> list[Rule]:
        q = select(Rule).order_by(Rule.id)
        if family:
            q = q.where(Rule.family == family)
        return list(self.s.scalars(q))

    def get(self, rule_id: str) -> Rule | None:
        return self.s.get(Rule, rule_id)

    def update(
        self,
        rule_id: str,
        actor: str,
        *,
        enabled: bool | None = None,
        weight: float | None = None,
        note: str = "",
    ) -> RulesetVersion:
        """Change a rule's flag and/or weight; always creates a new ruleset
        version and an audit entry."""
        rule = self.get(rule_id)
        if rule is None:
            raise KeyError(rule_id)
        before = {"enabled": rule.enabled, "weight": rule.current_weight}
        if enabled is not None:
            rule.enabled = enabled
        if weight is not None:
            if not 0.0 <= weight <= 1.0:
                raise ValueError("weight must be within 0..1")
            rule.current_weight = weight
        self.s.flush()
        current = self.current_version()
        library_version = current.id.split("+r")[0] if current else "0.0.0"
        version = self._new_version(library_version, actor, note or f"update {rule_id}")
        AuditRepo(self.s).record(
            actor,
            "rule.update",
            "rule",
            rule_id,
            {
                "before": before,
                "after": {"enabled": rule.enabled, "weight": rule.current_weight},
                "ruleset_version": version.id,
            },
        )
        return version


class ConsoleRepo:
    """Test & Validation Console storage: test profiles, review notes, golden runs.

    Test profiles live in their own table, separate from real users.
    """

    def __init__(self, session: Session) -> None:
        self.s = session

    # -- test profiles -----------------------------------------------------------------
    # Each tester's saved births are private to that tester (created_by = login);
    # samples (kind="sample", created_by=SAMPLES) are shared by everyone.

    SAMPLES = "samples"

    @staticmethod
    def birth_key(inputs: Mapping[str, Any]) -> str:
        """Fingerprint of the birth itself (not the name): same birth, same key."""
        place = inputs.get("place") or {}
        canonical = {
            "date": inputs.get("date"),
            "time": inputs.get("time"),
            "acc": inputs.get("time_accuracy"),
            "lat": round(float(place.get("latitude", 0.0)), 4),
            "lng": round(float(place.get("longitude", 0.0)), 4),
            "tz": place.get("timezone"),
            "off": inputs.get("utc_offset"),
        }
        return hashlib.sha256(json.dumps(canonical, sort_keys=True).encode()).hexdigest()

    def _own(self, user: str, profile_id: uuid.UUID) -> TestProfile | None:
        row = self.s.get(TestProfile, profile_id)
        return row if row is not None and row.created_by == user else None

    def save_profile(self, label: str, inputs: dict[str, Any], created_by: str) -> TestProfile:
        """Save (or update) a tester's named profile; same birth, same row."""
        return self.remember(created_by, label, inputs, explicit_label=True)

    def remember(
        self,
        user: str,
        label: str,
        inputs: dict[str, Any],
        *,
        explicit_label: bool = False,
        mark_used: bool = True,
    ) -> TestProfile:
        """Auto-save a computed birth for this tester. A birth already saved
        is only marked as used (and renamed when a name was given)."""
        key = self.birth_key(inputs)
        row = self.s.scalar(
            select(TestProfile).where(TestProfile.created_by == user, TestProfile.birth_key == key)
        )
        now = datetime.now(UTC) if mark_used else None
        if row is None:
            row = TestProfile(
                label=label, inputs=json.dumps(inputs, sort_keys=True), created_by=user,
                kind="saved", birth_key=key, last_used_at=now,
            )  # fmt: skip
            self.s.add(row)
        else:
            if now is not None:
                row.last_used_at = now
            if explicit_label or inputs.get("name"):
                row.label = label
                row.inputs = json.dumps(inputs, sort_keys=True)
        self.s.flush()
        return row

    def touch(self, user: str, profile_id: uuid.UUID) -> None:
        """A tester loaded one of their profiles (or a sample)."""
        row = self.s.get(TestProfile, profile_id)
        if row is not None and row.created_by == user:
            row.last_used_at = datetime.now(UTC)
            self.s.flush()

    def list_profiles(self, user: str | None = None) -> list[TestProfile]:
        """A tester's own profiles (pinned, then most recently used) followed
        by the shared samples. ``user=None``: every profile (admin/tests)."""
        q = select(TestProfile)
        if user is not None:
            q = q.where((TestProfile.created_by == user) | (TestProfile.kind == "sample"))
        rows = list(self.s.scalars(q))
        self._backfill_keys([r for r in rows if r.birth_key is None])

        def order(r: TestProfile) -> tuple[int, int, float]:
            used = (r.last_used_at or r.created_at).timestamp()
            return (r.kind == "sample", not r.pinned, -used)

        return sorted(rows, key=order)

    def _backfill_keys(self, rows: list[TestProfile]) -> None:
        """Fingerprint profiles saved before the history columns existed. When
        a tester saved the same birth twice back then, only the newest copy
        gets the fingerprint; older copies stay visible and are left as is."""
        if not rows:
            return
        users = {r.created_by for r in rows}
        taken = {
            (u, k)
            for u, k in self.s.execute(
                select(TestProfile.created_by, TestProfile.birth_key).where(
                    TestProfile.created_by.in_(users), TestProfile.birth_key.is_not(None)
                )
            ).all()
        }
        for r in sorted(rows, key=lambda r: r.created_at, reverse=True):
            key = self.birth_key(json.loads(r.inputs))
            if (r.created_by, key) not in taken:
                r.birth_key = key
                taken.add((r.created_by, key))
        self.s.flush()

    def load_profile(self, profile_id: uuid.UUID) -> dict[str, Any] | None:
        row = self.s.get(TestProfile, profile_id)
        return None if row is None else dict(json.loads(row.inputs))

    def last_for(self, user: str) -> TestProfile | None:
        """The tester's most recently used profile (restored at sign-in)."""
        return self.s.scalar(
            select(TestProfile)
            .where(TestProfile.created_by == user, TestProfile.last_used_at.is_not(None))
            .order_by(TestProfile.last_used_at.desc())
            .limit(1)
        )

    def rename(self, user: str, profile_id: uuid.UUID, label: str) -> bool:
        row = self._own(user, profile_id)
        if row is None or not label.strip():
            return False
        row.label = label.strip()[:100]
        self.s.flush()
        return True

    def set_pinned(self, user: str, profile_id: uuid.UUID, pinned: bool) -> bool:
        row = self._own(user, profile_id)
        if row is None:
            return False
        row.pinned = pinned
        self.s.flush()
        return True

    def delete_profile(self, profile_id: uuid.UUID, user: str | None = None) -> bool:
        """Delete a profile; with ``user``, only that tester's own (never a sample)."""
        row = self.s.get(TestProfile, profile_id)
        if row is None or (user is not None and (row.created_by != user or row.kind == "sample")):
            return False
        self.s.delete(row)
        self.s.flush()
        return True

    def clear_unpinned(self, user: str) -> int:
        rows = list(
            self.s.scalars(
                select(TestProfile).where(
                    TestProfile.created_by == user,
                    TestProfile.kind == "saved",
                    TestProfile.pinned.is_(False),
                )
            )
        )
        for r in rows:
            self.s.delete(r)
        self.s.flush()
        return len(rows)

    def ensure_samples(self, samples: list[tuple[str, dict[str, Any]]]) -> int:
        """Add the shared sample births once (idempotent); returns how many were added."""
        added = 0
        for label, inputs in samples:
            key = self.birth_key(inputs)
            row = self.s.scalar(
                select(TestProfile).where(
                    TestProfile.created_by == self.SAMPLES, TestProfile.birth_key == key
                )
            )
            if row is None:
                self.s.add(
                    TestProfile(
                        label=label, inputs=json.dumps(inputs, sort_keys=True),
                        created_by=self.SAMPLES, kind="sample", birth_key=key,
                    )  # fmt: skip
                )
                added += 1
            elif row.label != label:
                row.label = label
        self.s.flush()
        return added

    # -- review notes ------------------------------------------------------------------

    def add_note(
        self,
        *,
        tester_name: str,
        tab: str,
        verdict: str,
        comment: str,
        chart_input: dict[str, Any],
        versions: dict[str, Any],
        finding_id: str | None = None,
    ) -> ReviewNote:
        # correct/incorrect/unsure (Stage 3A tabs); agree/disagree/unsure for
        # question answers (Stage 7A "Ask a Question" tab).
        if verdict not in ("correct", "incorrect", "unsure", "agree", "disagree"):
            raise ValueError("verdict must be correct, incorrect, agree, disagree or unsure")
        note = ReviewNote(
            subject_type="finding" if finding_id else "tab",
            subject_id=finding_id or tab,
            verdict=verdict,
            comment=comment,
            tester_name=tester_name,
            tab=tab,
            finding_id=finding_id,
            chart_input=json.dumps(chart_input, sort_keys=True),
            versions=versions,
        )
        self.s.add(note)
        self.s.flush()
        return note

    def notes(self) -> list[ReviewNote]:
        return list(self.s.scalars(select(ReviewNote).order_by(ReviewNote.created_at)))

    # -- golden runs -------------------------------------------------------------------

    def record_golden_run(self, **fields: Any) -> GoldenRun:
        run = GoldenRun(**fields)
        self.s.add(run)
        self.s.flush()
        return run

    def golden_runs(self) -> list[GoldenRun]:
        return list(self.s.scalars(select(GoldenRun).order_by(GoldenRun.created_at)))


class HoroscopeRepo:
    """Generated horoscopes. ``save`` is idempotent: one row per subject,
    period, language and versions (unique index uq_horoscopes_identity)."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def save(self, payload: Any, *, profile_id: uuid.UUID | None = None) -> bool:
        """Store a ``horoscope.models.Horoscope``; False if it already existed."""
        v = payload.versions
        stmt = (
            pg_insert(Horoscope)
            .values(
                id=uuid.uuid4(),
                scope="profile" if profile_id else "sign",
                sign=None if profile_id else payload.moon_sign,
                profile_id=profile_id,
                period=payload.period,
                start_date=payload.start,
                end_date=payload.end,
                language=payload.language,
                payload=payload.model_dump(mode="json"),
                engine_version=v.engine_version,
                ruleset_version=v.ruleset_version,
                template_version=v.template_version,
                model_version=v.model_version,
                scoring_version=v.scoring_version,
            )
            .on_conflict_do_nothing()
            .returning(Horoscope.id)
        )
        return self.s.execute(stmt).scalar_one_or_none() is not None

    def find(
        self, *, sign: int, period: str, start: Any, language: str, versions: dict[str, str]
    ) -> Horoscope | None:
        q = select(Horoscope).where(
            Horoscope.scope == "sign",
            Horoscope.sign == sign,
            Horoscope.period == period,
            Horoscope.start_date == start,
            Horoscope.language == language,
            *(getattr(Horoscope, k) == val for k, val in versions.items()),
        )
        return self.s.scalars(q).first()

    def count(self, *, period: str, start: Any, versions: dict[str, str]) -> int:
        q = select(Horoscope).where(
            Horoscope.scope == "sign",
            Horoscope.period == period,
            Horoscope.start_date == start,
            *(getattr(Horoscope, k) == val for k, val in versions.items()),
        )
        return len(self.s.scalars(q).all())


class PredictionRepo:
    """Checkable predictions (feedback in Stage 7). Ids are deterministic
    (uuid5), so saving the same horoscope twice stores nothing new."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def save_from_horoscope(
        self,
        profile_id: uuid.UUID,
        horoscope: Any,
        *,
        scores: Mapping[str, tuple[int, Mapping[str, float]]] | None = None,
        shadow: Callable[[str, Mapping[str, float]], dict[str, Any]] | None = None,
    ) -> int:
        """Store a horoscope's predictions; returns how many were new.

        ``scores`` (area -> (live score, factor contributions), from
        ``horoscope.scoring.PeriodScore``) is stored for learning; ``shadow``
        (period, contributions) -> record adds the shadow model's view
        (learning.shadow.ShadowScorer.record)."""
        v = horoscope.versions
        new = 0
        for p in horoscope.predictions:
            score, contrib = (scores or {}).get(p.area, (None, {}))
            stmt = (
                pg_insert(Prediction)
                .values(
                    id=p.prediction_id,
                    profile_id=profile_id,
                    source="horoscope",
                    rule_ids=list(p.rule_ids),
                    life_area=p.area,
                    window_start=p.window_start,
                    window_end=p.window_end,
                    text_key=p.text_key,
                    engine_version=v.engine_version,
                    ruleset_version=v.ruleset_version,
                    template_version=v.template_version,
                    model_version=v.model_version,
                    scoring_version=v.scoring_version,
                    kind=p.kind,
                    period=horoscope.period,
                    score=score,
                    contributions=dict(contrib),
                    shadow=shadow(horoscope.period, contrib) if shadow and contrib else {},
                )
                .on_conflict_do_nothing()
                .returning(Prediction.id)
            )
            new += self.s.execute(stmt).scalar_one_or_none() is not None
        return new

    def for_profile(self, profile_id: uuid.UUID) -> list[Prediction]:
        q = (
            select(Prediction)
            .where(Prediction.profile_id == profile_id)
            .order_by(Prediction.window_end)
        )
        return list(self.s.scalars(q))

    def get(self, prediction_id: uuid.UUID) -> Prediction | None:
        return self.s.get(Prediction, prediction_id)


# ---------------------------------------------------------------- Stage 7


class EventError(ValueError):
    """A life event was rejected (code is a stable error code)."""

    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.detail = detail


ONBOARDING_MIN, ONBOARDING_MAX = 3, 5


class EventRepo:
    """Life events of a birth profile (notes encrypted)."""

    def __init__(self, session: Session) -> None:
        self.s = session

    @staticmethod
    def normalise(fields: dict[str, Any]) -> dict[str, Any]:
        """Month/year precision dates are stored as the first day of the month/year."""
        when: date = fields["event_date"]
        precision = fields.get("date_precision", "day")
        if precision == "month":
            when = when.replace(day=1)
        elif precision == "year":
            when = when.replace(month=1, day=1)
        return {**fields, "event_date": when}

    def _check(self, profile: BirthProfile, fields: Mapping[str, Any], today: date) -> None:
        """Reject impossible dates, compared at the event's own precision."""
        when: date = fields["event_date"]
        precision = fields.get("date_precision", "day")
        birth = date.fromisoformat(profile.birth_date)

        def key(d: date) -> tuple[int, ...]:
            return {"day": (d.year, d.month, d.day), "month": (d.year, d.month)}.get(
                precision, (d.year,)
            )

        if key(when) > key(today):
            raise EventError("event_in_future", f"{when.isoformat()} is after {today.isoformat()}")
        if key(when) < key(birth):
            raise EventError("event_before_birth", f"{when.isoformat()} is before the birth date")

    def duplicate(self, profile_id: uuid.UUID, type_: str, when: date) -> LifeEvent | None:
        return self.s.scalar(
            select(LifeEvent).where(
                LifeEvent.profile_id == profile_id,
                LifeEvent.type == type_,
                LifeEvent.event_date == when,
            )
        )

    def add(self, profile: BirthProfile, today: date, **fields: Any) -> LifeEvent:
        """Add one event; the same type on the same date is a duplicate (409)."""
        fields = self.normalise(fields)
        self._check(profile, fields, today)
        if self.duplicate(profile.id, fields["type"], fields["event_date"]) is not None:
            raise EventError("duplicate_event")
        event = LifeEvent(profile_id=profile.id, **fields)
        self.s.add(event)
        self.s.flush()
        return event

    def add_batch(
        self, profile: BirthProfile, today: date, items: list[dict[str, Any]]
    ) -> list[LifeEvent]:
        """Onboarding: 3-5 past events, all or nothing."""
        if not ONBOARDING_MIN <= len(items) <= ONBOARDING_MAX:
            raise EventError("event_batch_size", f"send {ONBOARDING_MIN}-{ONBOARDING_MAX} events")
        keys = [(n["type"], n["event_date"]) for n in map(self.normalise, items)]
        if len(set(keys)) != len(keys):
            raise EventError("duplicate_event", "the batch repeats an event")
        return [self.add(profile, today, **i) for i in items]

    def list(self, profile_id: uuid.UUID) -> list[LifeEvent]:
        return list(
            self.s.scalars(
                select(LifeEvent)
                .where(LifeEvent.profile_id == profile_id)
                .order_by(LifeEvent.event_date, LifeEvent.created_at)
            )
        )

    def get(self, profile_id: uuid.UUID, event_id: uuid.UUID) -> LifeEvent | None:
        return self.s.scalar(
            select(LifeEvent).where(LifeEvent.id == event_id, LifeEvent.profile_id == profile_id)
        )

    def delete(self, profile_id: uuid.UUID, event_id: uuid.UUID) -> bool:
        event = self.get(profile_id, event_id)
        if event is None:
            return False
        self.s.delete(event)
        self.s.flush()
        return True

    def set_verified(
        self, profile_id: uuid.UUID, event_id: uuid.UUID, verified: bool, actor: str
    ) -> LifeEvent | None:
        event = self.get(profile_id, event_id)
        if event is None:
            return None
        event.verified = verified
        self.s.flush()
        AuditRepo(self.s).record(
            actor, "event.verify", "life_event", str(event_id), {"verified": verified}
        )
        return event


class FeedbackRepo:
    """Prediction check-ins. A prediction becomes pending once its window has
    ended; answers can be revised. Thumbs up/down live in ReactionRepo."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def pending(self, profile_ids: Iterable[uuid.UUID], today: date) -> list[Prediction]:
        ids = list(profile_ids)
        if not ids:
            return []
        answered = select(PredictionFeedback.prediction_id)
        q = (
            select(Prediction)
            .where(
                Prediction.profile_id.in_(ids),
                Prediction.window_end < today,
                Prediction.id.not_in(answered),
            )
            .order_by(Prediction.window_end, Prediction.id)
        )
        return list(self.s.scalars(q))

    def submit(
        self,
        prediction: Prediction,
        user_id: uuid.UUID,
        outcome: str,
        comment: str | None,
        today: date,
    ) -> PredictionFeedback:
        """Record (or revise) a check-in; only after the window has ended."""
        if prediction.window_end >= today:
            raise EventError("feedback_not_due", f"window ends {prediction.window_end.isoformat()}")
        row = self.s.scalar(
            select(PredictionFeedback).where(
                PredictionFeedback.prediction_id == prediction.id,
                PredictionFeedback.user_id == user_id,
            )
        )
        if row is None:
            row = PredictionFeedback(prediction_id=prediction.id, user_id=user_id)
            self.s.add(row)
        row.outcome, row.comment = outcome, comment
        self.s.flush()
        return row

    def for_profile(self, profile_id: uuid.UUID) -> list[tuple[Prediction, PredictionFeedback]]:
        q = (
            select(Prediction, PredictionFeedback)
            .join(PredictionFeedback, PredictionFeedback.prediction_id == Prediction.id)
            .where(Prediction.profile_id == profile_id)
            .order_by(Prediction.window_end)
        )
        return [(p, f) for p, f in self.s.execute(q).all()]


class ReactionRepo:
    """Horoscope thumbs up/down: engagement only (never an accuracy label)."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def set(
        self,
        user_id: uuid.UUID,
        *,
        scope: str,
        period: str,
        start: date,
        reaction: str,
        sign: int | None = None,
        profile_id: uuid.UUID | None = None,
    ) -> HoroscopeReaction:
        if reaction not in ("up", "down"):
            raise ValueError("reaction must be up or down")
        stmt = (
            pg_insert(HoroscopeReaction)
            .values(
                id=uuid.uuid4(),
                user_id=user_id,
                scope=scope,
                sign=sign,
                profile_id=profile_id,
                period=period,
                start_date=start,
                reaction=reaction,
            )
            .on_conflict_do_update(
                index_elements=["user_id", "scope", "sign", "profile_id", "period", "start_date"],
                set_={"reaction": reaction, "updated_at": func.now()},
            )
            .returning(HoroscopeReaction.id)
        )
        rid = self.s.execute(stmt).scalar_one()
        self.s.flush()
        row = self.s.get(HoroscopeReaction, rid)
        assert row is not None  # noqa: S101 (just written)
        self.s.refresh(row)
        return row

    def counts(self) -> dict[str, int]:
        q = select(HoroscopeReaction.reaction, func.count()).group_by(HoroscopeReaction.reaction)
        return {r: int(n) for r, n in self.s.execute(q).all()}


CONSOLE_UID_PREFIX = "console:"
IMPORT_UID_PREFIX = "import:"


class SubjectRepo:
    """Console test profiles backed by a birth profile under an internal
    (non-Firebase) user, so life events, predictions and consent work for
    them exactly as for app users."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def ensure(self, test_profile_id: uuid.UUID) -> BirthProfile | None:
        tp = self.s.get(TestProfile, test_profile_id)
        if tp is None:
            return None
        if tp.birth_profile_id is not None:
            existing = self.s.get(BirthProfile, tp.birth_profile_id)
            if existing is not None:
                return existing
        inputs = json.loads(tp.inputs)
        user = UserRepo(self.s).get_or_create(f"{CONSOLE_UID_PREFIX}{tp.id}")
        user.roles = ["console"]
        profile = self.create_profile(user, label=tp.label, inputs=inputs)
        tp.birth_profile_id = profile.id
        self.s.flush()
        return profile

    def create_profile(self, user: User, *, label: str, inputs: Mapping[str, Any]) -> BirthProfile:
        """A birth profile from console inputs: the BirthDetails fields (date,
        time, time_accuracy, place, utc_offset) plus an optional ``training``
        block (gender, birth_time_source, rodden_rating, origin)."""
        place = inputs["place"]
        extra = dict(inputs.get("training") or {})
        profile = BirthProfile(
            user_id=user.id,
            relation="self",
            gender=extra.get("gender") or "undisclosed",
            name=label,
            birth_date=str(inputs["date"]),
            birth_time=inputs.get("time"),
            place_name=place.get("name") or "",
            place_id=place.get("geoname_id"),
            region=place.get("region"),
            latitude=float(place["latitude"]),
            longitude=float(place["longitude"]),
            tz_name=place["timezone"],
            utc_offset_override=inputs.get("utc_offset"),
            time_accuracy=inputs.get("time_accuracy")
            or ("exact" if inputs.get("time") else "unknown"),
            birth_time_source=extra.get("birth_time_source"),
            rodden_rating=extra.get("rodden_rating"),
            settings={"origin": extra["origin"]} if extra.get("origin") else {},
        )
        self.s.add(profile)
        self.s.flush()
        return profile

    def profile(self, profile_id: uuid.UUID) -> BirthProfile | None:
        """A birth profile that belongs to a console or import subject."""
        p = self.s.get(BirthProfile, profile_id)
        if p is None:
            return None
        uid = self.s.get(User, p.user_id)
        if uid is None or not uid.firebase_uid.startswith((CONSOLE_UID_PREFIX, IMPORT_UID_PREFIX)):
            return None
        return p

    def owner(self, profile: BirthProfile) -> User:
        user = self.s.get(User, profile.user_id)
        assert user is not None  # noqa: S101 (FK)
        return user

    def list(self) -> list[tuple[TestProfile, BirthProfile | None]]:
        rows = self.s.scalars(select(TestProfile).order_by(TestProfile.created_at.desc()))
        out = []
        for tp in rows:
            bp = self.s.get(BirthProfile, tp.birth_profile_id) if tp.birth_profile_id else None
            out.append((tp, bp))
        return out

    def counts(self, profile_id: uuid.UUID) -> dict[str, int]:
        events = self.s.scalar(
            select(func.count()).select_from(LifeEvent).where(LifeEvent.profile_id == profile_id)
        )
        preds = self.s.scalar(
            select(func.count()).select_from(Prediction).where(Prediction.profile_id == profile_id)
        )
        fb = self.s.scalar(
            select(func.count())
            .select_from(PredictionFeedback)
            .join(Prediction, Prediction.id == PredictionFeedback.prediction_id)
            .where(Prediction.profile_id == profile_id)
        )
        return {
            "events": int(events or 0),
            "predictions": int(preds or 0),
            "feedback": int(fb or 0),
        }


LEARNING_LIVE_FLAG = "learning.live"
MODEL_STATUSES = ("shadow", "live", "retired")


class LearningRepo:
    """Model registry, the learning.live flag, training runs and the review queue."""

    def __init__(self, session: Session) -> None:
        self.s = session

    # -- flags ---------------------------------------------------------------------

    def flag(self, key: str) -> AppFlag | None:
        return self.s.get(AppFlag, key)

    def set_flag(self, key: str, value: dict[str, Any], actor: str) -> AppFlag:
        row = self.s.get(AppFlag, key)
        before = dict(row.value) if row else None
        if row is None:
            row = AppFlag(key=key, value=value, updated_by=actor)
            self.s.add(row)
        else:
            row.value, row.updated_by = value, actor
        self.s.flush()
        AuditRepo(self.s).record(actor, "flag.set", "flag", key, {"before": before, "after": value})
        self.s.refresh(row)
        return row

    def learning_live(self) -> bool:
        row = self.flag(LEARNING_LIVE_FLAG)
        return bool(row and row.value.get("live"))

    # -- models --------------------------------------------------------------------

    def add_model(self, **fields: Any) -> ModelVersion:
        row = ModelVersion(**fields)
        self.s.add(row)
        self.s.flush()
        return row

    def model(self, model_id: str) -> ModelVersion | None:
        return self.s.get(ModelVersion, model_id)

    def models(self, limit: int = 50) -> list[ModelVersion]:
        q = select(ModelVersion).order_by(ModelVersion.created_at.desc()).limit(limit)
        return list(self.s.scalars(q))

    def latest(self, status: str, name: str | None = None) -> ModelVersion | None:
        q = select(ModelVersion).where(ModelVersion.status == status)
        if name:
            q = q.where(ModelVersion.name == name)
        return self.s.scalars(q.order_by(ModelVersion.created_at.desc())).first()

    def promote(self, model_id: str, actor: str) -> ModelVersion:
        """Make a promotable model the live one (the previous live model is retired)."""
        row = self.model(model_id)
        if row is None:
            raise KeyError(model_id)
        if not row.promotable:
            raise EventError("model_not_promotable", "it did not beat both baselines")
        for old in self.s.scalars(select(ModelVersion).where(ModelVersion.status == "live")):
            if old.id != row.id:
                old.status = "retired"
        row.status = "live"
        self.s.flush()
        AuditRepo(self.s).record(actor, "model.promote", "model", model_id, {})
        return row

    def retire(self, model_id: str, actor: str) -> ModelVersion:
        row = self.model(model_id)
        if row is None:
            raise KeyError(model_id)
        row.status = "retired"
        self.s.flush()
        AuditRepo(self.s).record(actor, "model.retire", "model", model_id, {})
        return row

    # -- runs ----------------------------------------------------------------------

    def add_run(self, **fields: Any) -> TrainingRun:
        row = TrainingRun(**fields)
        self.s.add(row)
        self.s.flush()
        return row

    def latest_run(self, kind: str) -> TrainingRun | None:
        q = select(TrainingRun).where(TrainingRun.kind == kind, TrainingRun.status == "ok")
        return self.s.scalars(q.order_by(TrainingRun.created_at.desc())).first()

    def runs(self, limit: int = 20) -> list[TrainingRun]:
        q = select(TrainingRun).order_by(TrainingRun.created_at.desc()).limit(limit)
        return list(self.s.scalars(q))

    # -- review queue --------------------------------------------------------------

    def enqueue(self, kind: str, payload: dict[str, Any]) -> ReviewItem:
        row = ReviewItem(kind=kind, status="pending", payload=payload, note="")
        self.s.add(row)
        self.s.flush()
        return row

    def queue(self, status: str | None = "pending", limit: int = 50) -> list[ReviewItem]:
        q = select(ReviewItem)
        if status:
            q = q.where(ReviewItem.status == status)
        return list(self.s.scalars(q.order_by(ReviewItem.created_at, ReviewItem.id).limit(limit)))

    def decide(self, item_id: uuid.UUID, decision: str, actor: str, note: str) -> ReviewItem:
        row = self.s.get(ReviewItem, item_id)
        if row is None:
            raise KeyError(str(item_id))
        if decision not in ("approved", "rejected"):
            raise ValueError("decision must be approved or rejected")
        row.status, row.decided_by, row.note = decision, actor, note
        row.decided_at = datetime.now(UTC)
        self.s.flush()
        AuditRepo(self.s).record(
            actor, "review.decide", "review_item", str(item_id), {"decision": decision}
        )
        return row


@dataclass(frozen=True)
class ExportPerson:
    """One consented birth profile with its events and feedback (decrypted)."""

    profile: BirthProfile
    user: User
    events: list[LifeEvent]
    feedback: list[tuple[Prediction, PredictionFeedback]]
    backtests: list[BacktestResult] = field(default_factory=list)


def pending_profile_ids(session: Session) -> set[uuid.UUID]:
    """Birth profiles of participant submissions still waiting for review:
    never used for training or backtests until a team member approves them."""
    return set(
        session.scalars(
            select(TestProfile.birth_profile_id).where(
                TestProfile.review_status == "pending", TestProfile.birth_profile_id.is_not(None)
            )
        )
    )


class TrainingRepo:
    """Read-only queries for the nightly training export."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def consented(self) -> list[ExportPerson]:
        """Profiles of users who have training consent **now** and have not
        asked for deletion. Consent is read at run time, so a withdrawal
        excludes the user from the next and every later run."""
        users = list(
            self.s.scalars(
                select(User)
                .where(User.training_consent.is_(True), User.deletion_requested_at.is_(None))
                .order_by(User.id)
            )
        )
        out: list[ExportPerson] = []
        pending = pending_profile_ids(self.s)
        for u in users:
            profiles = self.s.scalars(
                select(BirthProfile).where(BirthProfile.user_id == u.id).order_by(BirthProfile.id)
            )
            for p in profiles:
                if p.id in pending:
                    continue  # participant submission not reviewed yet
                out.append(
                    ExportPerson(
                        profile=p,
                        user=u,
                        events=EventRepo(self.s).list(p.id),
                        feedback=FeedbackRepo(self.s).for_profile(p.id),
                        backtests=BacktestRepo(self.s).latest_for_profile(p.id),
                    )
                )
        return out

    def counts(self) -> dict[str, int]:
        def n(model: Any, *where: Any) -> int:
            return int(self.s.scalar(select(func.count()).select_from(model).where(*where)) or 0)

        return {
            "users": n(User),
            "consented_users": n(User, User.training_consent.is_(True)),
            "events": n(LifeEvent),
            "predictions": n(Prediction),
            "feedback": n(PredictionFeedback),
            "reactions": n(HoroscopeReaction),
        }


# ---------------------------------------------------------------- Stage 7A


class QuestionRepo:
    """Questions, their answers and their window predictions."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def save(
        self,
        profile_id: uuid.UUID,
        answer: Any,
        *,
        topic_area: str | None,
        windows: list[Mapping[str, Any]],
    ) -> tuple[Question, bool]:
        """Store a ``horoscope.questions.models.Answer`` and one prediction
        per window (``windows``: score, contributions, factor ids). Idempotent
        on the deterministic question id; returns (row, created)."""
        existing = self.s.get(Question, answer.question_id)
        if existing is not None:
            return existing, False
        v = answer.versions
        q = Question(
            id=answer.question_id,
            profile_id=profile_id,
            language=answer.language,
            text=answer.text,
            topic=answer.intake.topic,
            question_type=answer.intake.question_type,
            refused=answer.refused,
            as_of=answer.as_of,
            range_months=answer.intake.time_range_months,
            payload=answer.model_dump_json(exclude={"text", "working"}),
            engine_version=v.engine_version,
            ruleset_version=v.ruleset_version,
            template_version=v.template_version,
            model_version=v.model_version,
            timing_version=v.timing_version,
            topics_version=v.topics_version,
        )
        self.s.add(q)
        self.s.flush()
        for w, extra in zip(answer.windows, windows, strict=True):
            self.s.execute(
                pg_insert(Prediction)
                .values(
                    id=w.prediction_id,
                    profile_id=profile_id,
                    source="question",
                    rule_ids=list(extra.get("factor_ids", [])),
                    life_area=topic_area or "overall",
                    window_start=w.start,
                    window_end=w.end,
                    text_key=f"questions:window.{w.confidence}",  # i18n: ignore (stored key)
                    engine_version=v.engine_version,
                    ruleset_version=v.ruleset_version,
                    template_version=v.template_version,
                    model_version=v.model_version,
                    scoring_version=v.timing_version,
                    kind="positive",
                    period=None,
                    score=w.score,
                    contributions=dict(extra.get("contributions", {})),
                    shadow={},
                    question_id=q.id,
                    topic=answer.intake.topic,
                )
                .on_conflict_do_nothing()
            )
        self.s.flush()
        return q, True

    def list(self, profile_id: uuid.UUID, limit: int = 50) -> list[Question]:
        return list(
            self.s.scalars(
                select(Question)
                .where(Question.profile_id == profile_id)
                .order_by(Question.created_at.desc(), Question.id)
                .limit(limit)
            )
        )


@dataclass(frozen=True)
class BacktestCase:
    """A verified past event of a consented person (decrypted)."""

    profile: BirthProfile
    event: LifeEvent


class BacktestRepo:
    """Backtest cases, runs and results."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def cases(self, event_types: Iterable[str], today: date) -> list[BacktestCase]:
        """Verified events (day or month precision, in the past) of profiles
        whose user has training consent now and has not asked for deletion."""
        types = list(event_types)
        q = (
            select(BirthProfile, LifeEvent)
            .join(LifeEvent, LifeEvent.profile_id == BirthProfile.id)
            .join(User, User.id == BirthProfile.user_id)
            .where(
                User.training_consent.is_(True),
                User.deletion_requested_at.is_(None),
                LifeEvent.verified.is_(True),
                LifeEvent.date_precision.in_(["day", "month"]),
                LifeEvent.type.in_(types),
                LifeEvent.event_date < today,
            )
            .order_by(BirthProfile.id, LifeEvent.event_date, LifeEvent.id)
        )
        pending = pending_profile_ids(self.s)
        return [BacktestCase(p, e) for p, e in self.s.execute(q).all() if p.id not in pending]

    def save_run(
        self,
        *,
        run_by: str,
        params: Mapping[str, Any],
        summary: Mapping[str, Any],
        versions: Mapping[str, Any],
        results: Iterable[Mapping[str, Any]],
    ) -> BacktestRun:
        run = BacktestRun(run_by=run_by, params=dict(params), summary=dict(summary),
                          versions=dict(versions))  # fmt: skip
        self.s.add(run)
        self.s.flush()
        for r in results:
            self.s.add(BacktestResult(run_id=run.id, **r))
        self.s.flush()
        return run

    VALIDATION = "validation"  # params["mode"] of single past-event validations

    def runs(self, limit: int = 20) -> list[BacktestRun]:
        """Backtest runs (single past-event validations are listed separately)."""
        mode = BacktestRun.params["mode"].astext
        return list(
            self.s.scalars(
                select(BacktestRun)
                .where(mode.is_(None) | (mode != self.VALIDATION))
                .order_by(BacktestRun.created_at.desc(), BacktestRun.id)
                .limit(limit)
            )
        )

    def validations(self, profile_id: uuid.UUID) -> list[tuple[BacktestRun, BacktestResult]]:
        """Past-event validations of one person, newest first."""
        q = (
            select(BacktestRun, BacktestResult)
            .join(BacktestResult, BacktestResult.run_id == BacktestRun.id)
            .where(
                BacktestResult.profile_id == profile_id,
                BacktestRun.params["mode"].astext == self.VALIDATION,
            )
            .order_by(BacktestRun.created_at.desc())
        )
        return [(r, x) for r, x in self.s.execute(q).all()]

    def results(self, run_id: uuid.UUID) -> list[BacktestResult]:
        return list(
            self.s.scalars(
                select(BacktestResult)
                .where(BacktestResult.run_id == run_id)
                .order_by(BacktestResult.id)
            )
        )

    def latest_for_profile(self, profile_id: uuid.UUID) -> list[BacktestResult]:
        """Results of the newest backtest run that included this profile, plus
        every past-event validation of this profile (one result each, so a new
        validation never hides the batch results)."""
        mode = BacktestRun.params["mode"].astext
        batch = mode.is_(None) | (mode != self.VALIDATION)
        run_id = self.s.scalar(
            select(BacktestResult.run_id)
            .join(BacktestRun, BacktestRun.id == BacktestResult.run_id)
            .where(BacktestResult.profile_id == profile_id, batch)
            .order_by(BacktestRun.created_at.desc())
            .limit(1)
        )
        out: list[BacktestResult] = []
        if run_id is not None:
            out = list(
                self.s.scalars(
                    select(BacktestResult)
                    .where(BacktestResult.run_id == run_id, BacktestResult.profile_id == profile_id)
                    .order_by(BacktestResult.id)
                )
            )
        return out + [x for _, x in reversed(self.validations(profile_id))]


class DeviceRepo:
    """Push-notification devices. The token is encrypted; its SHA-256 finds
    a re-registered token (also when another account signs in on the same
    phone, which moves the device to that account)."""

    def __init__(self, session: Session) -> None:
        self.s = session

    @staticmethod
    def token_hash(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def register(
        self, user_id: uuid.UUID, token: str, platform: str, language: str, daily: bool
    ) -> tuple[Device, bool]:
        h = self.token_hash(token)
        row = self.s.scalar(select(Device).where(Device.token_hash == h))
        created = row is None
        if row is None:
            row = Device(token_hash=h, token=token)
            self.s.add(row)
        row.user_id, row.platform, row.language, row.daily_horoscope = (
            user_id,
            platform,
            language,
            daily,
        )
        self.s.flush()
        return row, created

    def list(self, user_id: uuid.UUID) -> list[Device]:
        return list(
            self.s.scalars(
                select(Device)
                .where(Device.user_id == user_id)
                .order_by(Device.created_at, Device.id)
            )
        )

    def delete(self, user_id: uuid.UUID, device_id: uuid.UUID) -> bool:
        row = self.s.scalar(select(Device).where(Device.id == device_id, Device.user_id == user_id))
        if row is None:
            return False
        self.s.delete(row)
        self.s.flush()
        return True


# ---------------------------------------------------------------- data collection (Step 2)

INVITE_SOURCES = ("friends_family", "astrologer_case", "beta_user", "other")


def invite_token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class InviteRepo:
    """One-time participant links. The token is returned once at creation;
    only its SHA-256 is stored."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def create(
        self, *, label: str, source: str, created_by: str, language: str, expires_at: datetime
    ) -> tuple[ParticipantInvite, str]:
        import secrets

        token = secrets.token_urlsafe(24)
        row = ParticipantInvite(
            token_hash=invite_token_hash(token), label=label, source=source,
            created_by=created_by, language=language, expires_at=expires_at,
        )  # fmt: skip
        self.s.add(row)
        self.s.flush()
        return row, token

    def by_token(self, token: str) -> ParticipantInvite | None:
        if not token or len(token) > 128:
            return None
        return self.s.scalar(
            select(ParticipantInvite).where(
                ParticipantInvite.token_hash == invite_token_hash(token)
            )
        )

    def for_tester(self, created_by: str, limit: int = 200) -> list[ParticipantInvite]:
        return list(
            self.s.scalars(
                select(ParticipantInvite)
                .where(ParticipantInvite.created_by == created_by)
                .order_by(ParticipantInvite.created_at.desc(), ParticipantInvite.id)
                .limit(limit)
            )
        )

    def get(self, invite_id: uuid.UUID, created_by: str) -> ParticipantInvite | None:
        row = self.s.get(ParticipantInvite, invite_id)
        return row if row is not None and row.created_by == created_by else None

    @staticmethod
    def status(row: ParticipantInvite, now: datetime) -> str:
        if row.used_at is not None:
            return "used"
        if row.revoked_at is not None:
            return "revoked"
        return "expired" if row.expires_at <= now else "open"


class CollectRepo:
    """People collected for the accuracy programme: the review queue and the
    progress counts."""

    def __init__(self, session: Session) -> None:
        self.s = session

    def pending(self, created_by: str | None = None) -> list[TestProfile]:
        q = select(TestProfile).where(TestProfile.review_status == "pending")
        if created_by is not None:
            q = q.where(TestProfile.created_by == created_by)
        return list(self.s.scalars(q.order_by(TestProfile.created_at, TestProfile.id)))

    def people(self) -> list[tuple[TestProfile, BirthProfile, User]]:
        """Every console person with a birth profile (all testers)."""
        q = (
            select(TestProfile, BirthProfile, User)
            .join(BirthProfile, BirthProfile.id == TestProfile.birth_profile_id)
            .join(User, User.id == BirthProfile.user_id)
            .where(TestProfile.kind == "saved")
            .order_by(TestProfile.id)
        )
        return [(tp, bp, u) for tp, bp, u in self.s.execute(q).all()]

    def delete_person(self, tp: TestProfile) -> None:
        """Remove a rejected submission completely: test profile, birth
        profile (events, predictions cascade) and its internal user."""
        bp = self.s.get(BirthProfile, tp.birth_profile_id) if tp.birth_profile_id else None
        user = self.s.get(User, bp.user_id) if bp is not None else None
        self.s.execute(
            update(ParticipantInvite)
            .where(ParticipantInvite.test_profile_id == tp.id)
            .values(test_profile_id=None)
        )
        self.s.delete(tp)
        if bp is not None:
            self.s.delete(bp)
        if user is not None and user.firebase_uid.startswith(
            (CONSOLE_UID_PREFIX, IMPORT_UID_PREFIX)
        ):
            self.s.delete(user)
        self.s.flush()
