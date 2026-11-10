#!/usr/bin/env python3
"""Create a console tester login entry for KUNDALI_CONSOLE_USERS.

    uv run python scripts/console_user.py alice            # prompts for a password
    uv run python scripts/console_user.py alice --generate # random password, printed once

Prints ``alice:<hash>``; join several entries with ';' in the env variable.
"""

from __future__ import annotations

import argparse
import getpass
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.console.auth import hash_password


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("name")
    ap.add_argument("--generate", action="store_true", help="generate a random password")
    args = ap.parse_args(argv)
    if ":" in args.name or ";" in args.name:
        print("name must not contain ':' or ';'", file=sys.stderr)
        return 1
    if args.generate:
        password = secrets.token_urlsafe(12)
        print(f"password for {args.name}: {password}", file=sys.stderr)
    else:
        password = getpass.getpass(f"password for {args.name}: ")
        if len(password) < 10:
            print("use at least 10 characters", file=sys.stderr)
            return 1
    print(f"{args.name}:{hash_password(password)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
