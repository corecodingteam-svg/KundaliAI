"""SQLAlchemy 2.0 models. Personal data columns are encrypted (``EncryptedText``).

Migrations: ``alembic upgrade head`` (db/migrations).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any, ClassVar

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    MetaData,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

from db.crypto import get_cipher

NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base with stable constraint names (clean migrations)."""

    metadata = MetaData(naming_convention=NAMING)
    type_annotation_map: ClassVar[dict[Any, Any]] = {dict[str, Any]: JSONB, list[Any]: JSONB}


class EncryptedText(TypeDecorator[str]):
    """Text stored as AES-256-GCM ciphertext (bytea), bound to its column."""

    impl = LargeBinary
    cache_ok = True

    def __init__(self, context: str) -> None:
        super().__init__()
        self.context = context

    def process_bind_param(self, value: str | None, dialect: Any) -> bytes | None:
        return None if value is None else get_cipher().encrypt(value, self.context)

    def process_result_value(self, value: bytes | None, dialect: Any) -> str | None:
        return None if value is None else get_cipher().decrypt(bytes(value), self.context)


def _uuid() -> uuid.UUID:
    return uuid.uuid4()


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


VERSION_COLUMNS = ("engine_version", "ruleset_version", "template_version", "model_version")


class User(TimestampMixin, Base):
    """An app user (identity is Firebase; we store only the uid)."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    firebase_uid: Mapped[str] = mapped_column(String(128), unique=True)
    language: Mapped[str] = mapped_column(String(8), default="en")
    roles: Mapped[list[Any]] = mapped_column(default=list)
    training_consent: Mapped[bool] = mapped_column(Boolean, default=False)
    training_consent_version: Mapped[str | None] = mapped_column(String(32))
    training_consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    terms_version: Mapped[str | None] = mapped_column(String(32))
    terms_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deletion_requested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    profiles: Mapped[list[BirthProfile]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class BirthProfile(TimestampMixin, Base):
    """A birth chart owner (self or family). Personal fields are encrypted."""

    __tablename__ = "birth_profiles"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    relation: Mapped[str] = mapped_column(String(16))
    gender: Mapped[str] = mapped_column(String(16), default="undisclosed")
    name: Mapped[str] = mapped_column(EncryptedText("birth_profiles.name"))
    birth_date: Mapped[str] = mapped_column(EncryptedText("birth_profiles.birth_date"))
    birth_time: Mapped[str | None] = mapped_column(EncryptedText("birth_profiles.birth_time"))
    place_name: Mapped[str] = mapped_column(EncryptedText("birth_profiles.place_name"))
    place_id: Mapped[int | None] = mapped_column(Integer, comment="GeoNames id")
    region: Mapped[str | None] = mapped_column(String(16))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    tz_name: Mapped[str] = mapped_column(String(64))
    utc_offset_override: Mapped[str | None] = mapped_column(String(9))
    time_accuracy: Mapped[str] = mapped_column(String(16), default="exact")
    settings: Mapped[dict[str, Any]] = mapped_column(default=dict)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped[User] = relationship(back_populates="profiles")


class ComputedChart(TimestampMixin, Base):
    """Cached engine output for a profile + settings + engine version."""

    __tablename__ = "computed_charts"
    __table_args__ = (UniqueConstraint("profile_id", "settings_hash", "engine_version"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    profile_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE"), index=True
    )
    settings_hash: Mapped[str] = mapped_column(String(64))
    engine_version: Mapped[str] = mapped_column(String(32))
    payload: Mapped[dict[str, Any]] = mapped_column()


class RulesetVersion(TimestampMixin, Base):
    """An immutable snapshot of rule enable flags and weights."""

    __tablename__ = "ruleset_versions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    parent_id: Mapped[str | None] = mapped_column(String(32))
    created_by: Mapped[str] = mapped_column(String(128))
    note: Mapped[str] = mapped_column(Text, default="")
    snapshot: Mapped[dict[str, Any]] = mapped_column(
        comment="rule id -> {enabled, weight, version}"
    )
    is_current: Mapped[bool] = mapped_column(Boolean, default=False, index=True)


class Rule(Base):
    """A rule from rules/library, with its admin-controlled weight and flag."""

    __tablename__ = "rules"

    id: Mapped[str] = mapped_column(String(96), primary_key=True)
    family: Mapped[str] = mapped_column(String(32), index=True)
    yaml_source: Mapped[str] = mapped_column(Text)
    base_weight: Mapped[float] = mapped_column(Float)
    current_weight: Mapped[float] = mapped_column(Float)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    version: Mapped[str] = mapped_column(String(16))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class Template(TimestampMixin, Base):
    """Interpretation template variants (filled in Stage 5)."""

    __tablename__ = "templates"
    __table_args__ = (UniqueConstraint("key", "language", "period", "version"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    key: Mapped[str] = mapped_column(String(128), index=True)
    language: Mapped[str] = mapped_column(String(8))
    period: Mapped[str | None] = mapped_column(String(16))
    variants: Mapped[list[Any]] = mapped_column()
    version: Mapped[str] = mapped_column(String(16))
    status: Mapped[str] = mapped_column(String(16), default="draft")


class Horoscope(TimestampMixin, Base):
    """A generated horoscope (generic by sign, or personal by profile)."""

    __tablename__ = "horoscopes"
    __table_args__ = (
        Index(
            "ix_horoscopes_lookup",
            "scope",
            "sign",
            "profile_id",
            "period",
            "start_date",
            "language",
        ),
        # One row per subject, period, language and versions: generation is
        # idempotent (NULL profile_id / sign compare equal).
        Index(
            "uq_horoscopes_identity",
            "scope",
            "sign",
            "profile_id",
            "period",
            "start_date",
            "language",
            "engine_version",
            "ruleset_version",
            "template_version",
            "model_version",
            "scoring_version",
            unique=True,
            postgresql_nulls_not_distinct=True,
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    scope: Mapped[str] = mapped_column(String(8), comment="sign | profile")
    sign: Mapped[int | None] = mapped_column(Integer)
    profile_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE")
    )
    period: Mapped[str] = mapped_column(String(16))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    language: Mapped[str] = mapped_column(String(8))
    payload: Mapped[dict[str, Any]] = mapped_column()
    engine_version: Mapped[str] = mapped_column(String(32))
    ruleset_version: Mapped[str] = mapped_column(String(32))
    template_version: Mapped[str] = mapped_column(String(32))
    model_version: Mapped[str] = mapped_column(String(32))
    scoring_version: Mapped[str] = mapped_column(String(32), server_default="")


class Prediction(TimestampMixin, Base):
    """A checkable prediction (from a horoscope or a question answer)."""

    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    profile_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE"), index=True
    )
    source: Mapped[str] = mapped_column(String(16), comment="horoscope | question")
    rule_ids: Mapped[list[Any]] = mapped_column(default=list)
    life_area: Mapped[str] = mapped_column(String(32))
    window_start: Mapped[date] = mapped_column(Date)
    window_end: Mapped[date] = mapped_column(Date, index=True)
    text_key: Mapped[str] = mapped_column(String(128))
    engine_version: Mapped[str] = mapped_column(String(32))
    ruleset_version: Mapped[str] = mapped_column(String(32))
    template_version: Mapped[str] = mapped_column(String(32))
    model_version: Mapped[str] = mapped_column(String(32))
    scoring_version: Mapped[str] = mapped_column(String(32), server_default="")


class LifeEvent(TimestampMixin, Base):
    """A life event reported for a profile (note encrypted)."""

    __tablename__ = "life_events"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    profile_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE"), index=True
    )
    type: Mapped[str] = mapped_column(String(32))
    event_date: Mapped[date] = mapped_column(Date)
    date_precision: Mapped[str] = mapped_column(String(8), default="day")
    note: Mapped[str | None] = mapped_column(EncryptedText("life_events.note"))
    verified: Mapped[bool] = mapped_column(Boolean, default=False)


class PredictionFeedback(TimestampMixin, Base):
    """Did a prediction come true?"""

    __tablename__ = "prediction_feedback"
    __table_args__ = (UniqueConstraint("prediction_id", "user_id"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    prediction_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("predictions.id", ondelete="CASCADE"), index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    outcome: Mapped[str] = mapped_column(String(16))
    comment: Mapped[str | None] = mapped_column(EncryptedText("prediction_feedback.comment"))


class ModelVersion(TimestampMixin, Base):
    """An ML model registered from MLflow (shadow / live / retired)."""

    __tablename__ = "model_versions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16), default="shadow")
    mlflow_run_id: Mapped[str | None] = mapped_column(String(64))
    metrics: Mapped[dict[str, Any]] = mapped_column(default=dict)


class Device(TimestampMixin, Base):
    """A push-notification device (token encrypted)."""

    __tablename__ = "devices"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    token: Mapped[str] = mapped_column(EncryptedText("devices.token"))
    platform: Mapped[str] = mapped_column(String(8))
    language: Mapped[str] = mapped_column(String(8), default="en")
    daily_horoscope: Mapped[bool] = mapped_column(Boolean, default=True)


class ReviewNote(TimestampMixin, Base):
    """An astrologer/tester verdict on a finding, interpretation or event."""

    __tablename__ = "review_notes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    subject_type: Mapped[str] = mapped_column(String(32))
    subject_id: Mapped[str] = mapped_column(String(128))
    verdict: Mapped[str] = mapped_column(String(16), comment="correct | incorrect | unsure")
    comment: Mapped[str] = mapped_column(Text, default="")
    # Console context (Stage 3A). Chart inputs are personal data: encrypted.
    tester_name: Mapped[str | None] = mapped_column(String(64), index=True)
    tab: Mapped[str | None] = mapped_column(String(32), index=True)
    finding_id: Mapped[str | None] = mapped_column(String(96), index=True)
    chart_input: Mapped[str | None] = mapped_column(EncryptedText("review_notes.chart_input"))
    versions: Mapped[dict[str, Any]] = mapped_column(default=dict)


class TestProfile(TimestampMixin, Base):
    """Console-only saved test chart (separate from real users). The label and
    inputs are encrypted because testers may enter real births."""

    __tablename__ = "test_profiles"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    label: Mapped[str] = mapped_column(EncryptedText("test_profiles.label"))
    inputs: Mapped[str] = mapped_column(EncryptedText("test_profiles.inputs"), comment="JSON")
    created_by: Mapped[str] = mapped_column(String(64))


class GoldenRun(TimestampMixin, Base):
    """One run of the golden suite through the API (accuracy dashboard)."""

    __tablename__ = "golden_runs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    engine_version: Mapped[str] = mapped_column(String(32), index=True)
    ruleset_version: Mapped[str] = mapped_column(String(32))
    run_by: Mapped[str] = mapped_column(String(64))
    total: Mapped[int] = mapped_column(Integer)
    passed: Mapped[int] = mapped_column(Integer)
    independent: Mapped[int] = mapped_column(Integer)
    self_generated: Mapped[int] = mapped_column(Integer)
    details: Mapped[dict[str, Any]] = mapped_column(default=dict)


class AuditLog(Base):
    """Append-only record of admin and data-rights actions (no personal data)."""

    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
    actor: Mapped[str] = mapped_column(String(128))
    action: Mapped[str] = mapped_column(String(64))
    entity_type: Mapped[str] = mapped_column(String(32))
    entity_id: Mapped[str] = mapped_column(String(128))
    details: Mapped[dict[str, Any]] = mapped_column(default=dict)


ENCRYPTED_COLUMNS = {
    "birth_profiles": ("name", "birth_date", "birth_time", "place_name"),
    "life_events": ("note",),
    "prediction_feedback": ("comment",),
    "devices": ("token",),
    "test_profiles": ("label", "inputs"),
    "review_notes": ("chart_input",),
}
