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


class Tenant(TimestampMixin, Base):
    """A client application that calls the API server-to-server with its own API key (multi-tenant
    mode). Only a SHA-256 hash of the key is stored; ``key_prefix`` identifies it in listings.
    Users created through a tenant key carry its ``tenant_id`` and a ``tenant:<slug>:`` uid prefix,
    so profiles, charts and predictions of different tenants never mix."""

    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    slug: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    key_hash: Mapped[str] = mapped_column(String(64), unique=True, comment="SHA-256 of the API key")
    key_prefix: Mapped[str] = mapped_column(String(16))
    role: Mapped[str] = mapped_column(String(16), default="user", server_default="user")
    rate_limit_per_minute: Mapped[int] = mapped_column(Integer, default=600, server_default="600")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    key_rotated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class TenantUsage(Base):
    """API calls of one tenant, aggregated per hour (India time), method, route template and
    status code (api.tenant_usage). No user ids, paths, query strings or bodies."""

    __tablename__ = "tenant_usage"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True
    )
    hour: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), primary_key=True, comment="Start of the hour, Asia/Kolkata"
    )
    method: Mapped[str] = mapped_column(String(8), primary_key=True)
    route: Mapped[str] = mapped_column(String(120), primary_key=True, comment="Route template")
    status: Mapped[int] = mapped_column(Integer, primary_key=True)
    calls: Mapped[int] = mapped_column(BigInteger, default=0)
    total_ms: Mapped[float] = mapped_column(Float, default=0.0)
    max_ms: Mapped[float] = mapped_column(Float, default=0.0)

    __table_args__ = (Index("ix_tenant_usage_hour", "hour"),)


class User(TimestampMixin, Base):
    """An app user. App accounts sign in with email + password (api.accounts): the email is stored
    encrypted and found through a keyed hash (``email_index``); the password only as a PBKDF2 hash.
    Internal users (console subjects, imports, dev callers) have a prefixed ``uid`` and no login."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    uid: Mapped[str] = mapped_column(String(128), unique=True)
    email_index: Mapped[str | None] = mapped_column(
        String(64), unique=True, comment="HMAC-SHA256 of the normalised email (lookup only)"
    )
    email: Mapped[str | None] = mapped_column(EncryptedText("users.email"))
    password_hash: Mapped[str | None] = mapped_column(String(160))
    token_version: Mapped[int] = mapped_column(
        Integer, default=0, server_default="0", comment="Bumped on logout/password change"
    )
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    language: Mapped[str] = mapped_column(String(8), default="en")
    roles: Mapped[list[Any]] = mapped_column(default=list)
    training_consent: Mapped[bool] = mapped_column(Boolean, default=False)
    training_consent_version: Mapped[str | None] = mapped_column(String(32))
    training_consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    terms_version: Mapped[str | None] = mapped_column(String(32))
    terms_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deletion_requested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    tenant_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        index=True,
        comment="Owning tenant (NULL = own app accounts and internal users)",
    )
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
    # Where the birth time comes from (Stage 7 training eligibility):
    # birth_certificate | hospital_record | family_memory | estimate; NULL = not asked.
    birth_time_source: Mapped[str | None] = mapped_column(String(24))
    # Rodden rating for imported/astrologer cases: AA | A | B | C | DD.
    rodden_rating: Mapped[str | None] = mapped_column(String(2))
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
    # Stage 7: what produced the prediction and what the shadow model says.
    kind: Mapped[str | None] = mapped_column(String(8), comment="positive | caution")
    period: Mapped[str | None] = mapped_column(String(16))
    score: Mapped[int | None] = mapped_column(Integer, comment="Live area score 0-100")
    contributions: Mapped[dict[str, Any]] = mapped_column(
        default=dict, server_default="{}", comment="factor id -> contribution (live weights)"
    )
    shadow: Mapped[dict[str, Any]] = mapped_column(
        default=dict,
        server_default="{}",
        comment="{model_version, score, kind, weights_hash} from the shadow model",
    )
    # Stage 7A: question answers (one prediction per window).
    question_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"), index=True
    )
    topic: Mapped[str | None] = mapped_column(String(32), comment="Question topic")


class Question(TimestampMixin, Base):
    """A question and its answer (Stage 7A). The question text and the answer
    payload are personal data: encrypted. The id is deterministic (subject,
    question, as-of date, versions), so asking again is idempotent."""

    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    profile_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE"), index=True
    )
    language: Mapped[str] = mapped_column(String(8))
    text: Mapped[str | None] = mapped_column(EncryptedText("questions.text"))
    topic: Mapped[str | None] = mapped_column(String(32))
    question_type: Mapped[str] = mapped_column(String(16))
    refused: Mapped[bool] = mapped_column(Boolean, default=False)
    as_of: Mapped[date] = mapped_column(Date)
    range_months: Mapped[int] = mapped_column(Integer)
    payload: Mapped[str] = mapped_column(EncryptedText("questions.payload"), comment="Answer JSON")
    engine_version: Mapped[str] = mapped_column(String(32))
    ruleset_version: Mapped[str] = mapped_column(String(32))
    template_version: Mapped[str] = mapped_column(String(32))
    model_version: Mapped[str] = mapped_column(String(32))
    timing_version: Mapped[str] = mapped_column(String(32))
    topics_version: Mapped[str] = mapped_column(String(32))


class BacktestRun(TimestampMixin, Base):
    """One backtest run (scripts/run_backtest.py or the console)."""

    __tablename__ = "backtest_runs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    run_by: Mapped[str] = mapped_column(String(64))
    params: Mapped[dict[str, Any]] = mapped_column(default=dict)
    summary: Mapped[dict[str, Any]] = mapped_column(default=dict)
    versions: Mapped[dict[str, Any]] = mapped_column(default=dict)


class BacktestResult(Base):
    """One event's backtest: where the real event month fell. No dates of
    birth or names; the profile link is kept for consent filtering and is
    removed with the profile."""

    __tablename__ = "backtest_results"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    run_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("backtest_runs.id", ondelete="CASCADE"), index=True
    )
    profile_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE"), index=True
    )
    event_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("life_events.id", ondelete="CASCADE")
    )
    topic: Mapped[str] = mapped_column(String(32), index=True)
    event_type: Mapped[str] = mapped_column(String(32))
    event_month: Mapped[date] = mapped_column(Date)
    as_of: Mapped[date] = mapped_column(Date)
    years_before: Mapped[int] = mapped_column(Integer)
    range_months: Mapped[int] = mapped_column(Integer)
    rank: Mapped[int] = mapped_column(Integer, comment="Rank of the event month (1 = best)")
    in_top1: Mapped[bool] = mapped_column(Boolean)
    in_top3: Mapped[bool] = mapped_column(Boolean)
    distance: Mapped[int] = mapped_column(Integer, comment="Months to the nearest window")
    window_months: Mapped[int] = mapped_column(Integer)
    random_hit: Mapped[float] = mapped_column(Float, comment="Expected hit rate of random windows")
    random_distance: Mapped[float] = mapped_column(Float)
    age_hit: Mapped[bool] = mapped_column(Boolean)
    age_distance: Mapped[int] = mapped_column(Integer)
    engine_version: Mapped[str] = mapped_column(String(32))
    timing_version: Mapped[str] = mapped_column(String(32))
    topics_version: Mapped[str] = mapped_column(String(32))
    model_version: Mapped[str] = mapped_column(String(32))


class LifeEvent(TimestampMixin, Base):
    """A life event reported for a profile (note encrypted)."""

    __tablename__ = "life_events"
    __table_args__ = (Index("ix_life_events_identity", "profile_id", "type", "event_date"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    profile_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE"), index=True
    )
    type: Mapped[str] = mapped_column(String(32))
    event_date: Mapped[date] = mapped_column(Date)
    date_precision: Mapped[str] = mapped_column(String(8), default="day")
    note: Mapped[str | None] = mapped_column(EncryptedText("life_events.note"))
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    source: Mapped[str] = mapped_column(
        String(16), default="user", server_default="user", comment="user | astrologer | import"
    )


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
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class HoroscopeReaction(TimestampMixin, Base):
    """Thumbs up/down on a horoscope: engagement only, never an accuracy label."""

    __tablename__ = "horoscope_reactions"
    __table_args__ = (
        Index(
            "uq_horoscope_reactions_identity",
            "user_id",
            "scope",
            "sign",
            "profile_id",
            "period",
            "start_date",
            unique=True,
            postgresql_nulls_not_distinct=True,
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    scope: Mapped[str] = mapped_column(String(8), comment="sign | profile")
    sign: Mapped[int | None] = mapped_column(Integer)
    profile_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="CASCADE")
    )
    period: Mapped[str] = mapped_column(String(16))
    start_date: Mapped[date] = mapped_column(Date)
    reaction: Mapped[str] = mapped_column(String(8), comment="up | down")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class ModelVersion(TimestampMixin, Base):
    """An ML model registered from MLflow (shadow / live / retired)."""

    __tablename__ = "model_versions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16), default="shadow")
    mlflow_run_id: Mapped[str | None] = mapped_column(String(64))
    metrics: Mapped[dict[str, Any]] = mapped_column(default=dict)
    # Stage 7: tuned weights (rule weights + horoscope factor weights), the
    # data snapshot they came from and the promotion decision.
    params: Mapped[dict[str, Any]] = mapped_column(default=dict, server_default="{}")
    snapshot_hash: Mapped[str | None] = mapped_column(String(64))
    promotable: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class AppFlag(Base):
    """Admin-controlled switches (e.g. ``learning.live``). Changes are audited."""

    __tablename__ = "app_flags"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[dict[str, Any]] = mapped_column(default=dict)
    updated_by: Mapped[str] = mapped_column(String(128))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class TrainingRun(TimestampMixin, Base):
    """One nightly export or weekly retraining run (no personal data)."""

    __tablename__ = "training_runs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    kind: Mapped[str] = mapped_column(String(16), index=True, comment="export | retrain")
    status: Mapped[str] = mapped_column(String(16), comment="ok | failed")
    snapshot_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    snapshot_uri: Mapped[str | None] = mapped_column(Text)
    model_version: Mapped[str | None] = mapped_column(String(64))
    mlflow_run_id: Mapped[str | None] = mapped_column(String(64))
    report: Mapped[dict[str, Any]] = mapped_column(default=dict)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ReviewItem(TimestampMixin, Base):
    """Admin review queue: interpretations, event labels and rule candidates
    (rule discovery never writes rules directly)."""

    __tablename__ = "review_queue_items"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    kind: Mapped[str] = mapped_column(
        String(24), index=True, comment="interpretation | event_label | rule_candidate"
    )
    status: Mapped[str] = mapped_column(
        String(16), default="pending", index=True, comment="pending | approved | rejected"
    )
    payload: Mapped[dict[str, Any]] = mapped_column(default=dict)
    decided_by: Mapped[str | None] = mapped_column(String(128))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str] = mapped_column(Text, default="")


class Device(TimestampMixin, Base):
    """A push-notification device (token encrypted)."""

    __tablename__ = "devices"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    token: Mapped[str] = mapped_column(EncryptedText("devices.token"))
    # SHA-256 of the token: finds a re-registered token without decrypting.
    token_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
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
    # One row per birth per tester (birth_key = SHA-256 of the birth details).
    __table_args__ = (UniqueConstraint("created_by", "birth_key"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    label: Mapped[str] = mapped_column(EncryptedText("test_profiles.label"))
    inputs: Mapped[str] = mapped_column(EncryptedText("test_profiles.inputs"), comment="JSON")
    created_by: Mapped[str] = mapped_column(String(128), comment="Tester login (private)")
    kind: Mapped[str] = mapped_column(
        String(8), default="saved", server_default="saved", comment="saved | sample"
    )
    pinned: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    birth_key: Mapped[str | None] = mapped_column(String(64))
    # Stage 7: life events, predictions and consent need a birth profile;
    # created on demand under an internal (non-account) user.
    birth_profile_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("birth_profiles.id", ondelete="SET NULL"), index=True
    )
    # Accuracy programme, Step 2: where a person's data came from, and the
    # review state of a participant's own submission (null = team-entered,
    # counts at once; pending = waits in the review queue; approved).
    source: Mapped[str | None] = mapped_column(
        String(16), comment="friends_family | astrologer_case | beta_user | other"
    )
    review_status: Mapped[str | None] = mapped_column(
        String(8), index=True, comment="pending | approved (null: team-entered)"
    )


class ParticipantInvite(TimestampMixin, Base):
    """A one-time link for a person to enter their own birth details and past
    life events (accuracy programme, Step 2). Only the SHA-256 of the token
    is stored; the label (the team's note on who it is for) is encrypted."""

    __tablename__ = "participant_invites"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=_uuid)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    label: Mapped[str] = mapped_column(EncryptedText("participant_invites.label"))
    source: Mapped[str] = mapped_column(String(16))
    created_by: Mapped[str] = mapped_column(String(128), index=True, comment="Tester login")
    language: Mapped[str] = mapped_column(String(8), default="en")
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    test_profile_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("test_profiles.id", ondelete="SET NULL")
    )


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
