#!/usr/bin/env python3
"""Grant or remove the tester/admin role (Firebase custom claim ``role``).

    export KUNDALI_FIREBASE_CREDENTIALS=~/secrets/firebase-kundali.json
    uv run python scripts/set_role.py tester@example.com tester
    uv run python scripts/set_role.py <uid> admin
    uv run python scripts/set_role.py tester@example.com none   # back to a plain user

The service-account JSON is read from the environment variable only and is
never copied into the repository. Other custom claims are kept. The user
must sign in again (or refresh their ID token) for the new role to apply.
The change is recorded in the audit log when the database is reachable.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

ROLES = ("tester", "admin", "none")


def resolve_uid(auth: Any, app: Any, who: str) -> str:
    """A uid from an email address or a uid."""
    if "@" in who:
        return str(auth.get_user_by_email(who, app=app).uid)
    return str(auth.get_user(who, app=app).uid)


def new_claims(current: dict[str, Any] | None, role: str) -> dict[str, Any]:
    """Custom claims with ``role`` set (or removed for ``none``)."""
    claims = dict(current or {})
    if role == "none":
        claims.pop("role", None)
    else:
        claims["role"] = role
    return claims


def main(argv: list[str] | None = None, auth: Any = None, app: Any = None) -> int:
    """Entry point (``auth``/``app`` are injectable for tests)."""
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("who", help="email address or Firebase uid")
    ap.add_argument("role", choices=ROLES)
    args = ap.parse_args(argv)

    from api.settings import get_settings

    if auth is None:
        if not get_settings().firebase_credentials:
            print(
                "Set KUNDALI_FIREBASE_CREDENTIALS to the service-account JSON path first.",
                file=sys.stderr,
            )
            return 2
        from firebase_admin import auth as fb_auth

        from api.auth import firebase_app

        auth, app = fb_auth, firebase_app()
    uid = resolve_uid(auth, app, args.who)
    user = auth.get_user(uid, app=app)
    claims = new_claims(user.custom_claims, args.role)
    auth.set_custom_user_claims(uid, claims or None, app=app)
    _audit(uid, args.role)
    print(f"role for {uid}: {args.role} (takes effect at the next token refresh)")
    return 0


def _audit(uid: str, role: str) -> None:
    try:
        from db.repositories import AuditRepo, UserRepo
        from db.session import session_scope

        with session_scope() as s:
            user = UserRepo(s).get_or_create(uid)
            AuditRepo(s).record("set_role.py", "role.set", "user", str(user.id), {"role": role})
    except Exception as exc:  # the claim is set; the audit entry is best effort
        print(f"(audit log not written: {type(exc).__name__})", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
