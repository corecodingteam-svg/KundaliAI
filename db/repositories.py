"""Repository layer: all SQL lives here (API routers and services never write SQL).

Repositories take a ``Session`` and never commit; callers own the transaction
(``db.session.session_scope``).
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from db.models import (
    AuditLog,
    BirthProfile,
    ComputedChart,
    GoldenRun,
    Horoscope,
    Prediction,
    ReviewNote,
    Rule,
    RulesetVersion,
    TestProfile,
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
        user = self.s.scalar(select(User).where(User.firebase_uid == firebase_uid))
        if user is None:
            user = User(firebase_uid=firebase_uid, language=language, roles=["user"])
            self.s.add(user)
            self.s.flush()
        return user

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

    def save_profile(self, label: str, inputs: dict[str, Any], created_by: str) -> TestProfile:
        row = TestProfile(
            label=label, inputs=json.dumps(inputs, sort_keys=True), created_by=created_by
        )
        self.s.add(row)
        self.s.flush()
        return row

    def list_profiles(self) -> list[TestProfile]:
        return list(self.s.scalars(select(TestProfile).order_by(TestProfile.created_at.desc())))

    def load_profile(self, profile_id: uuid.UUID) -> dict[str, Any] | None:
        row = self.s.get(TestProfile, profile_id)
        return None if row is None else dict(json.loads(row.inputs))

    def delete_profile(self, profile_id: uuid.UUID) -> bool:
        row = self.s.get(TestProfile, profile_id)
        if row is None:
            return False
        self.s.delete(row)
        self.s.flush()
        return True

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
        if verdict not in ("correct", "incorrect", "unsure"):
            raise ValueError("verdict must be correct, incorrect or unsure")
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

    def save_from_horoscope(self, profile_id: uuid.UUID, horoscope: Any) -> int:
        """Store a horoscope's predictions; returns how many were new."""
        v = horoscope.versions
        new = 0
        for p in horoscope.predictions:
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
