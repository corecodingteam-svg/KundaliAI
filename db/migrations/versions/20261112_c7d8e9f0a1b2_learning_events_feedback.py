"""Stage 7: life-event source, feedback, engagement, learning registry

Revision ID: c7d8e9f0a1b2
Revises: b6c1d2e3f4a5
Create Date: 2026-11-12 09:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c7d8e9f0a1b2"
down_revision: str | None = "b6c1d2e3f4a5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

JSONB = postgresql.JSONB(astext_type=sa.Text())


def _now() -> sa.Column[sa.DateTime]:
    return sa.Column(
        "updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
    )


def upgrade() -> None:
    # birth profiles: time source + Rodden rating (training eligibility)
    op.add_column("birth_profiles", sa.Column("birth_time_source", sa.String(24), nullable=True))
    op.add_column("birth_profiles", sa.Column("rodden_rating", sa.String(2), nullable=True))

    # life events: source
    op.add_column(
        "life_events",
        sa.Column(
            "source",
            sa.String(16),
            server_default="user",
            nullable=False,
            comment="user | astrologer | import",
        ),
    )
    op.create_index("ix_life_events_identity", "life_events", ["profile_id", "type", "event_date"])

    # predictions: live score, contributions, shadow
    op.add_column(
        "predictions",
        sa.Column("kind", sa.String(8), nullable=True, comment="positive | caution"),
    )
    op.add_column("predictions", sa.Column("period", sa.String(16), nullable=True))
    op.add_column(
        "predictions",
        sa.Column("score", sa.Integer(), nullable=True, comment="Live area score 0-100"),
    )
    op.add_column(
        "predictions",
        sa.Column(
            "contributions",
            JSONB,
            server_default="{}",
            nullable=False,
            comment="factor id -> contribution (live weights)",
        ),
    )
    op.add_column(
        "predictions",
        sa.Column(
            "shadow",
            JSONB,
            server_default="{}",
            nullable=False,
            comment="{model_version, score, kind, weights_hash} from the shadow model",
        ),
    )

    # feedback can be revised
    op.add_column("prediction_feedback", _now())

    # model registry
    op.add_column("model_versions", sa.Column("params", JSONB, server_default="{}", nullable=False))
    op.add_column("model_versions", sa.Column("snapshot_hash", sa.String(64), nullable=True))
    op.add_column(
        "model_versions",
        sa.Column("promotable", sa.Boolean(), server_default="false", nullable=False),
    )
    op.add_column("model_versions", _now())

    # console test profiles -> backing birth profile
    op.add_column("test_profiles", sa.Column("birth_profile_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(
        op.f("fk_test_profiles_birth_profile_id_birth_profiles"),
        "test_profiles",
        "birth_profiles",
        ["birth_profile_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        op.f("ix_test_profiles_birth_profile_id"), "test_profiles", ["birth_profile_id"]
    )

    op.create_table(
        "horoscope_reactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("scope", sa.String(8), nullable=False, comment="sign | profile"),
        sa.Column("sign", sa.Integer(), nullable=True),
        sa.Column("profile_id", sa.Uuid(), nullable=True),
        sa.Column("period", sa.String(16), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("reaction", sa.String(8), nullable=False, comment="up | down"),
        _now(),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_horoscope_reactions_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["profile_id"],
            ["birth_profiles.id"],
            name=op.f("fk_horoscope_reactions_profile_id_birth_profiles"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_horoscope_reactions")),
    )
    op.create_index(op.f("ix_horoscope_reactions_user_id"), "horoscope_reactions", ["user_id"])
    op.create_index(
        "uq_horoscope_reactions_identity",
        "horoscope_reactions",
        ["user_id", "scope", "sign", "profile_id", "period", "start_date"],
        unique=True,
        postgresql_nulls_not_distinct=True,
    )

    op.create_table(
        "app_flags",
        sa.Column("key", sa.String(64), nullable=False),
        sa.Column("value", JSONB, nullable=False),
        sa.Column("updated_by", sa.String(128), nullable=False),
        _now(),
        sa.PrimaryKeyConstraint("key", name=op.f("pk_app_flags")),
    )

    op.create_table(
        "training_runs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False, comment="export | retrain"),
        sa.Column("status", sa.String(16), nullable=False, comment="ok | failed"),
        sa.Column("snapshot_hash", sa.String(64), nullable=True),
        sa.Column("snapshot_uri", sa.Text(), nullable=True),
        sa.Column("model_version", sa.String(64), nullable=True),
        sa.Column("mlflow_run_id", sa.String(64), nullable=True),
        sa.Column("report", JSONB, nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_training_runs")),
    )
    op.create_index(op.f("ix_training_runs_kind"), "training_runs", ["kind"])
    op.create_index(op.f("ix_training_runs_snapshot_hash"), "training_runs", ["snapshot_hash"])

    op.create_table(
        "review_queue_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "kind",
            sa.String(24),
            nullable=False,
            comment="interpretation | event_label | rule_candidate",
        ),
        sa.Column("status", sa.String(16), nullable=False, comment="pending | approved | rejected"),
        sa.Column("payload", JSONB, nullable=False),
        sa.Column("decided_by", sa.String(128), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("note", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_review_queue_items")),
    )
    op.create_index(op.f("ix_review_queue_items_kind"), "review_queue_items", ["kind"])
    op.create_index(op.f("ix_review_queue_items_status"), "review_queue_items", ["status"])


def downgrade() -> None:
    op.drop_table("review_queue_items")
    op.drop_table("training_runs")
    op.drop_table("app_flags")
    op.drop_index("uq_horoscope_reactions_identity", table_name="horoscope_reactions")
    op.drop_table("horoscope_reactions")
    op.drop_index(op.f("ix_test_profiles_birth_profile_id"), table_name="test_profiles")
    op.drop_constraint(
        op.f("fk_test_profiles_birth_profile_id_birth_profiles"),
        "test_profiles",
        type_="foreignkey",
    )
    op.drop_column("test_profiles", "birth_profile_id")
    for col in ("updated_at", "promotable", "snapshot_hash", "params"):
        op.drop_column("model_versions", col)
    op.drop_column("prediction_feedback", "updated_at")
    for col in ("shadow", "contributions", "score", "period", "kind"):
        op.drop_column("predictions", col)
    op.drop_index("ix_life_events_identity", table_name="life_events")
    op.drop_column("life_events", "source")
    op.drop_column("birth_profiles", "rodden_rating")
    op.drop_column("birth_profiles", "birth_time_source")
