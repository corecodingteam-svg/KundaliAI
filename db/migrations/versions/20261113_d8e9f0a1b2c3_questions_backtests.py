"""Stage 7A: questions, question predictions, backtests

Revision ID: d8e9f0a1b2c3
Revises: c7d8e9f0a1b2
Create Date: 2026-11-13 09:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "d8e9f0a1b2c3"
down_revision: str | None = "c7d8e9f0a1b2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

JSONB = postgresql.JSONB(astext_type=sa.Text())


def _created() -> sa.Column[sa.DateTime]:
    return sa.Column(
        "created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
    )


def upgrade() -> None:
    op.create_table(
        "questions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("profile_id", sa.Uuid(), nullable=False),
        sa.Column("language", sa.String(8), nullable=False),
        sa.Column("text", sa.LargeBinary(), nullable=True),
        sa.Column("topic", sa.String(32), nullable=True),
        sa.Column("question_type", sa.String(16), nullable=False),
        sa.Column("refused", sa.Boolean(), nullable=False),
        sa.Column("as_of", sa.Date(), nullable=False),
        sa.Column("range_months", sa.Integer(), nullable=False),
        sa.Column("payload", sa.LargeBinary(), nullable=False, comment="Answer JSON"),
        sa.Column("engine_version", sa.String(32), nullable=False),
        sa.Column("ruleset_version", sa.String(32), nullable=False),
        sa.Column("template_version", sa.String(32), nullable=False),
        sa.Column("model_version", sa.String(32), nullable=False),
        sa.Column("timing_version", sa.String(32), nullable=False),
        sa.Column("topics_version", sa.String(32), nullable=False),
        _created(),
        sa.ForeignKeyConstraint(
            ["profile_id"],
            ["birth_profiles.id"],
            name=op.f("fk_questions_profile_id_birth_profiles"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_questions")),
    )
    op.create_index(op.f("ix_questions_profile_id"), "questions", ["profile_id"])

    op.add_column("predictions", sa.Column("question_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(
        op.f("fk_predictions_question_id_questions"),
        "predictions",
        "questions",
        ["question_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index(op.f("ix_predictions_question_id"), "predictions", ["question_id"])
    op.add_column(
        "predictions", sa.Column("topic", sa.String(32), nullable=True, comment="Question topic")
    )

    op.create_table(
        "backtest_runs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("run_by", sa.String(64), nullable=False),
        sa.Column("params", JSONB, nullable=False),
        sa.Column("summary", JSONB, nullable=False),
        sa.Column("versions", JSONB, nullable=False),
        _created(),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_backtest_runs")),
    )
    op.create_table(
        "backtest_results",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("run_id", sa.Uuid(), nullable=False),
        sa.Column("profile_id", sa.Uuid(), nullable=False),
        sa.Column("event_id", sa.Uuid(), nullable=True),
        sa.Column("topic", sa.String(32), nullable=False),
        sa.Column("event_type", sa.String(32), nullable=False),
        sa.Column("event_month", sa.Date(), nullable=False),
        sa.Column("as_of", sa.Date(), nullable=False),
        sa.Column("years_before", sa.Integer(), nullable=False),
        sa.Column("range_months", sa.Integer(), nullable=False),
        sa.Column(
            "rank", sa.Integer(), nullable=False, comment="Rank of the event month (1 = best)"
        ),
        sa.Column("in_top1", sa.Boolean(), nullable=False),
        sa.Column("in_top3", sa.Boolean(), nullable=False),
        sa.Column("distance", sa.Integer(), nullable=False, comment="Months to the nearest window"),
        sa.Column("window_months", sa.Integer(), nullable=False),
        sa.Column(
            "random_hit", sa.Float(), nullable=False, comment="Expected hit rate of random windows"
        ),
        sa.Column("random_distance", sa.Float(), nullable=False),
        sa.Column("age_hit", sa.Boolean(), nullable=False),
        sa.Column("age_distance", sa.Integer(), nullable=False),
        sa.Column("engine_version", sa.String(32), nullable=False),
        sa.Column("timing_version", sa.String(32), nullable=False),
        sa.Column("topics_version", sa.String(32), nullable=False),
        sa.Column("model_version", sa.String(32), nullable=False),
        sa.ForeignKeyConstraint(
            ["run_id"],
            ["backtest_runs.id"],
            name=op.f("fk_backtest_results_run_id_backtest_runs"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["profile_id"],
            ["birth_profiles.id"],
            name=op.f("fk_backtest_results_profile_id_birth_profiles"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["event_id"],
            ["life_events.id"],
            name=op.f("fk_backtest_results_event_id_life_events"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_backtest_results")),
    )
    for col in ("run_id", "profile_id", "topic"):
        op.create_index(op.f(f"ix_backtest_results_{col}"), "backtest_results", [col])


def downgrade() -> None:
    op.drop_table("backtest_results")
    op.drop_table("backtest_runs")
    op.drop_index(op.f("ix_predictions_question_id"), table_name="predictions")
    op.drop_constraint(
        op.f("fk_predictions_question_id_questions"), "predictions", type_="foreignkey"
    )
    op.drop_column("predictions", "topic")
    op.drop_column("predictions", "question_id")
    op.drop_index(op.f("ix_questions_profile_id"), table_name="questions")
    op.drop_table("questions")
