"""Accuracy programme Step 2: participant invite links, data source and
review status of console people

Revision ID: a1b2c3d4e5f6
Revises: f0a1b2c3d4e5
Create Date: 2026-11-16 09:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a1b2c3d4e5f6"
down_revision: str | None = "f0a1b2c3d4e5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "test_profiles",
        sa.Column(
            "source", sa.String(16),
            comment="friends_family | astrologer_case | beta_user | other",
        ),
    )  # fmt: skip
    op.add_column(
        "test_profiles",
        sa.Column("review_status", sa.String(8), comment="pending | approved (null: team-entered)"),
    )
    op.create_index(op.f("ix_test_profiles_review_status"), "test_profiles", ["review_status"])
    op.create_table("participant_invites", sa.Column("id", sa.Uuid(), nullable=False), sa.Column(
        "token_hash", sa.String(64), nullable=False
    ), sa.Column("label", sa.LargeBinary(), nullable=False), sa.Column(
        "source", sa.String(16), nullable=False
    ), sa.Column(
        "created_by", sa.String(128), nullable=False, comment="Tester login"
    ), sa.Column(
        "language", sa.String(8), nullable=False
    ), sa.Column(
        "expires_at", sa.DateTime(timezone=True), nullable=False
    ), sa.Column(
        "used_at", sa.DateTime(timezone=True)
    ), sa.Column(
        "revoked_at", sa.DateTime(timezone=True)
    ), sa.Column(
        "test_profile_id", sa.Uuid()
    ), sa.Column(
        "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
    ), sa.ForeignKeyConstraint(
        ["test_profile_id"],
        ["test_profiles.id"],
        name=op.f("fk_participant_invites_test_profile_id_test_profiles"),
        ondelete="SET NULL",
        ),  # fmt: skip
        sa.PrimaryKeyConstraint("id", name=op.f("pk_participant_invites")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_participant_invites_token_hash")),
    )
    op.create_index(
        op.f("ix_participant_invites_created_by"), "participant_invites", ["created_by"]
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_participant_invites_created_by"), table_name="participant_invites")
    op.drop_table("participant_invites")
    op.drop_index(op.f("ix_test_profiles_review_status"), table_name="test_profiles")
    op.drop_column("test_profiles", "review_status")
    op.drop_column("test_profiles", "source")
