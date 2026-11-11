"""Stage 8: device token hash (re-registration without decrypting tokens)

Revision ID: e9f0a1b2c3d4
Revises: d8e9f0a1b2c3
Create Date: 2026-11-14 09:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e9f0a1b2c3d4"
down_revision: str | None = "d8e9f0a1b2c3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("devices", sa.Column("token_hash", sa.String(64), nullable=True))
    op.create_unique_constraint(op.f("uq_devices_token_hash"), "devices", ["token_hash"])


def downgrade() -> None:
    op.drop_constraint(op.f("uq_devices_token_hash"), "devices", type_="unique")
    op.drop_column("devices", "token_hash")
