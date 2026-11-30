"""Access tokens for tests: real HS256 tokens signed with the dev/test auth key and verified by
the real api.accounts code path. With ``db_url`` set, each token's account row is created on
first use (the API never creates accounts from a token)."""

from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

import jwt
import pytest

from api import accounts

OTHER_KEY = b"x" * 48  # signs "forged" tokens


def account_uid(uid: str) -> str:
    """Test names become account uids (``u_`` prefix), except the reserved internal ones."""
    return uid if uid.startswith(("u_", "console", "import:", "dev:")) else f"u_{uid}"


@dataclass
class Tokens:
    """Builds access tokens; ``db_url`` makes sure each account exists."""

    db_url: str | None = None
    _seen: set[tuple[str, str]] = field(default_factory=set)

    def make(
        self,
        uid: str = "user-a",
        *,
        role: str | None = None,
        issuer: str = accounts.ISSUER,
        typ: str = "access",
        expires_in: int = 900,
        issued_ago: int = 10,
        forged: bool = False,
        extra: dict[str, Any] | None = None,
    ) -> str:
        sub = account_uid(uid)
        now = int(time.time())
        claims: dict[str, Any] = {
            "iss": issuer, "typ": typ, "sub": sub, "iat": now - issued_ago,
            "exp": now - issued_ago + expires_in, "role": role or "user", **(extra or {}),
        }  # fmt: skip
        if self.db_url and sub.startswith("u_"):
            self._ensure(sub, role or "user")
        key = OTHER_KEY if forged else accounts.auth_secret()
        return jwt.encode(claims, key, algorithm="HS256")

    def bearer(self, uid: str = "user-a", **kw: Any) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.make(uid, **kw)}"}

    def _ensure(self, uid: str, role: str) -> None:
        if (uid, role) in self._seen:
            return
        from sqlalchemy import create_engine, text

        engine = create_engine(self.db_url)  # type: ignore[arg-type]
        with engine.begin() as c:
            c.execute(
                text(
                    "INSERT INTO users (id, uid, language, roles, training_consent, token_version)"
                    " VALUES (gen_random_uuid(), :uid, 'en', CAST(:roles AS jsonb), false, 0)"
                    " ON CONFLICT (uid) DO UPDATE SET roles = EXCLUDED.roles"
                ),
                {"uid": uid, "roles": f'["{role}"]'},
            )
        engine.dispose()
        self._seen.add((uid, role))


@pytest.fixture
def accounts_tokens() -> Iterator[Tokens]:
    """Tokens signed with the dev/test key (the settings must be dev or test)."""
    accounts.reset_keys()
    yield Tokens()
    accounts.reset_keys()
