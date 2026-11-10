"""horoscope identity index and scoring_version

Revision ID: b6c1d2e3f4a5
Revises: aeb9e974b942
Create Date: 2026-11-11 09:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b6c1d2e3f4a5"
down_revision: str | None = "aeb9e974b942"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    for table in ("horoscopes", "predictions"):
        op.add_column(
            table,
            sa.Column("scoring_version", sa.String(length=32), server_default="", nullable=False),
        )
    op.create_index(
        "uq_horoscopes_identity",
        "horoscopes",
        [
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
        ],
        unique=True,
        postgresql_nulls_not_distinct=True,
    )


def downgrade() -> None:
    op.drop_index("uq_horoscopes_identity", table_name="horoscopes")
    for table in ("predictions", "horoscopes"):
        op.drop_column(table, "scoring_version")
