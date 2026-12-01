#!/usr/bin/env python3
"""Manage tenants: client applications that call the API with their own Client ID + Client Secret.
The console's Tenants page (admin role) does the same in the browser.

    uv run python scripts/tenant.py create grahvarta "GrahVarta"          # prints the secret ONCE
    uv run python scripts/tenant.py create partner "Partner" --role tester --rate 300
    uv run python scripts/tenant.py list
    uv run python scripts/tenant.py rotate grahvarta                      # new credentials
    uv run python scripts/tenant.py disable grahvarta | enable grahvarta

Only a SHA-256 hash is stored, so a lost Client Secret cannot be recovered: rotate it. Rotated or
disabled credentials stop working within about 30 seconds (per-process cache). Every change is
recorded in the audit log.
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _show(title: str, key: str) -> None:
    from api.tenants import split_key

    client_id, secret = split_key(key)
    print(f"{title} The Client Secret is shown only once; store it as a server secret.")
    print(f"Client ID:     {client_id}\nClient Secret: {secret}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create")
    c.add_argument("slug")
    c.add_argument("name")
    c.add_argument("--role", choices=("user", "tester"), default="user")
    c.add_argument("--rate", type=int, default=600, help="requests per minute for the tenant")
    sub.add_parser("list")
    for name in ("rotate", "disable", "enable"):
        sub.add_parser(name).add_argument("slug")
    args = ap.parse_args(argv)

    from sqlalchemy import select

    from api import tenants as t
    from db.models import Tenant
    from db.repositories import AuditRepo
    from db.session import session_scope

    with session_scope() as s:
        if args.cmd == "list":
            for row in s.scalars(select(Tenant).order_by(Tenant.slug)):
                state = "active" if row.is_active else "disabled"
                print(
                    f"{row.slug:24} {row.key_prefix:14} {row.role:7} {row.rate_limit_per_minute:>5}/min  {state}  {row.name}"
                )
            return 0
        if args.cmd == "create":
            if not t.valid_slug(args.slug):
                print("Slug: 3-40 lowercase letters, digits and dashes.", file=sys.stderr)
                return 2
            if s.scalar(select(Tenant).where(Tenant.slug == args.slug)) is not None:
                print(f"Tenant {args.slug} already exists (use rotate).", file=sys.stderr)
                return 1
            key, prefix = t.new_key()
            row = Tenant(slug=args.slug, name=args.name, key_hash=t.hash_key(key), key_prefix=prefix,
                         role=args.role, rate_limit_per_minute=args.rate)  # fmt: skip
            s.add(row)
            s.flush()
            AuditRepo(s).record("cli", "tenant_create", "tenant", str(row.id), {"slug": args.slug})
            _show(f"Tenant {args.slug} created.", key)
            return 0
        row = s.scalar(select(Tenant).where(Tenant.slug == args.slug))
        if row is None:
            print(f"No tenant {args.slug}.", file=sys.stderr)
            return 1
        if args.cmd == "rotate":
            key, prefix = t.new_key()
            row.key_hash, row.key_prefix, row.key_rotated_at = (
                t.hash_key(key),
                prefix,
                datetime.now(UTC),
            )
            AuditRepo(s).record("cli", "tenant_rotate", "tenant", str(row.id), {"slug": row.slug})
            _show(f"New credentials for {row.slug} (the old ones stop working).", key)
        else:
            row.is_active = args.cmd == "enable"
            AuditRepo(s).record(
                "cli", f"tenant_{args.cmd}", "tenant", str(row.id), {"slug": row.slug}
            )
            print(f"Tenant {row.slug} {args.cmd}d.")
        s.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
