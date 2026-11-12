"""Console: per-tester profile history (auto-saved births, samples, pins)

Revision ID: f0a1b2c3d4e5
Revises: e9f0a1b2c3d4
Create Date: 2026-11-15 09:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f0a1b2c3d4e5"
down_revision: str | None = "e9f0a1b2c3d4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "test_profiles", "created_by", type_=sa.String(128), existing_type=sa.String(64),
        comment="Tester login (private)", existing_nullable=False,
    )  # fmt: skip
    op.add_column(
        "test_profiles",
        sa.Column(
            "kind", sa.String(8), server_default="saved", nullable=False, comment="saved | sample"
        ),
    )
    op.add_column(
        "test_profiles", sa.Column("pinned", sa.Boolean(), server_default="false", nullable=False)
    )
    op.add_column("test_profiles", sa.Column("last_used_at", sa.DateTime(timezone=True)))
    op.add_column("test_profiles", sa.Column("birth_key", sa.String(64)))
    op.create_unique_constraint(
        op.f("uq_test_profiles_created_by"), "test_profiles", ["created_by", "birth_key"]
    )


def downgrade() -> None:
    op.drop_constraint(op.f("uq_test_profiles_created_by"), "test_profiles", type_="unique")
    for col in ("birth_key", "last_used_at", "pinned", "kind"):
        op.drop_column("test_profiles", col)
    op.alter_column(
        "test_profiles", "created_by", type_=sa.String(64), existing_type=sa.String(128),
        comment=None, existing_nullable=False,
    )  # fmt: skip
