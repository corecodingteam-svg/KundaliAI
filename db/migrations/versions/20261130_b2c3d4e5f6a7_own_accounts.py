"""Own email + password accounts instead of Firebase: users.firebase_uid becomes users.uid, and
users gain an encrypted email, its keyed lookup hash, a password hash, a token version and the
last sign-in time

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-11-30 09:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b2c3d4e5f6a7"
down_revision: str | None = "a1b2c3d4e5f6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Existing rows keep their id string (old Firebase uids simply never match a login).
    op.alter_column("users", "firebase_uid", new_column_name="uid")
    # Renaming the constraint renames its index too (names follow db.models.NAMING).
    op.execute("ALTER TABLE users RENAME CONSTRAINT uq_users_firebase_uid TO uq_users_uid")
    op.add_column(
        "users",
        sa.Column(
            "email_index",
            sa.String(64),
            comment="HMAC-SHA256 of the normalised email (lookup only)",
        ),
    )
    op.add_column("users", sa.Column("email", sa.LargeBinary()))
    op.add_column("users", sa.Column("password_hash", sa.String(160)))
    op.add_column(
        "users",
        sa.Column(
            "token_version", sa.Integer(), nullable=False, server_default="0",
            comment="Bumped on logout/password change",
        ),
    )  # fmt: skip
    op.add_column("users", sa.Column("last_login_at", sa.DateTime(timezone=True)))
    op.create_unique_constraint("uq_users_email_index", "users", ["email_index"])


def downgrade() -> None:
    op.drop_constraint("uq_users_email_index", "users", type_="unique")
    for col in ("last_login_at", "token_version", "password_hash", "email", "email_index"):
        op.drop_column("users", col)
    op.execute("ALTER TABLE users RENAME CONSTRAINT uq_users_uid TO uq_users_firebase_uid")
    op.alter_column("users", "uid", new_column_name="firebase_uid")
