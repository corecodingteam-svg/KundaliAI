#!/usr/bin/env python3
"""Set an account's role, and optionally create the account or reset its password.

    uv run python scripts/set_role.py tester@example.com tester
    uv run python scripts/set_role.py owner@example.com admin --create      # new account, password asked
    uv run python scripts/set_role.py owner@example.com admin --password    # reset the password too
    uv run python scripts/set_role.py tester@example.com none               # back to a plain user

Roles are stored on the account (``users.roles``) and reach the user's tokens at the next
refresh (at most 15 minutes). A password reset signs the account out everywhere. Passwords are
read from the terminal (``getpass``) or from ``KUNDALI_NEW_PASSWORD``, never from the command
line. Every change is recorded in the audit log.
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

ROLES = ("user", "tester", "admin", "none")


def _read_password() -> str:
    pw = os.environ.get("KUNDALI_NEW_PASSWORD")
    if pw:
        return pw
    first = getpass.getpass("New password: ")
    if first != getpass.getpass("Repeat it: "):
        raise SystemExit("The passwords do not match.")
    return first


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("email", help="the account's email address")
    ap.add_argument("role", choices=ROLES, help="none = plain user")
    ap.add_argument("--create", action="store_true", help="create the account if it does not exist")
    ap.add_argument("--password", action="store_true", help="set a new password (asked for)")
    args = ap.parse_args(argv)

    from sqlalchemy import select

    from api import accounts as a
    from api.auth_services import set_password
    from db import models as m
    from db.repositories import AuditRepo
    from db.session import session_scope

    email = a.normalise_email(args.email)
    if email is None:
        print("That is not a valid email address.", file=sys.stderr)
        return 2
    role = "user" if args.role == "none" else args.role
    with session_scope() as s:
        user = s.scalar(select(m.User).where(m.User.email_index == a.email_index(email)))
        created = False
        if user is None:
            if not args.create:
                print(f"No account for {email} (use --create to make one).", file=sys.stderr)
                return 1
            user = m.User(uid=a.new_uid(), email_index=a.email_index(email), email=email,
                          language="en", roles=[role])  # fmt: skip
            s.add(user)
            s.flush()
            created = True
        if created or args.password:
            try:
                set_password(s, user, _read_password())
            except ValueError as exc:
                print(f"Password not accepted: {exc}", file=sys.stderr)
                raise SystemExit(1) from exc
        user.roles = [role]
        s.flush()
        AuditRepo(s).record("set_role.py", "role.set", "user", str(user.id), {"role": role})
        if created:
            AuditRepo(s).record("set_role.py", "account.create", "user", str(user.id), {})
    print(f"{email}: role {role}{' (account created)' if created else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
