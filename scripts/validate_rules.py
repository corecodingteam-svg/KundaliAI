#!/usr/bin/env python3
"""Validate the rule library (run in CI). Exits 1 with a clear message on error.

uv run python scripts/validate_rules.py [library_dir]
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rules.dsl import LIBRARY_DIR, RuleError, load_library  # noqa: E402


def main(argv: list[str]) -> int:
    """Entry point."""
    directory = Path(argv[0]) if argv else LIBRARY_DIR
    try:
        lib = load_library(directory)
    except RuleError as exc:
        print(f"rule library invalid: {exc}", file=sys.stderr)
        return 1
    print(f"rule library {lib.version}: {len(lib.rules)} rules, {len(lib.remedies)} remedies OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
