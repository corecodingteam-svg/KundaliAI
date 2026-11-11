#!/usr/bin/env python3
"""Import the owner's training data sheet (or an astrologer case file in the
same format) into console test profiles + life events.

    uv run python scripts/import_training_data.py data/my_sheet.csv --dry-run
    uv run python scripts/import_training_data.py data/my_sheet.csv

Format: tests/golden/training_import_template.csv (one row per event; a
person with several events has several rows). Every row is validated and
problems are printed as ``row N, column C: problem``. By default nothing is
written when any row has an error; ``--skip-invalid`` imports the people
whose rows are all valid. Rows with consent_training = no are not imported
(and withdraw consent for a person imported earlier).

Only people with Rodden AA/A or a birth-certificate / hospital-record time
are used for training by default (learning/config/learning_v1.yaml); the
others are imported for the console but excluded by the pipeline.

Database: KUNDALI_DATABASE_URL (or --database-url). Place names are resolved
with the offline place index when lat/lng/tz are empty.
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _resolver() -> object:
    """Top place-search hit -> (lat, lng, tz), or None without the index."""
    try:
        from engine.geo import load_place_index

        index = load_place_index()
    except (FileNotFoundError, OSError):
        return None

    def resolve(name: str) -> tuple[float, float, str] | None:
        hits = []
        for q in (name, name.split(",")[0].strip()):
            hits = index.search(q, "en", limit=1) or index.search(q, "hi", limit=1)
            if hits:
                break
        if not hits:
            return None
        h = hits[0]
        return h.latitude, h.longitude, h.timezone

    return resolve


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    from horoscope.periods import IST
    from learning.importer import apply_plan, parse

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("file", type=Path, help="CSV in the training_import_template.csv format")
    ap.add_argument("--dry-run", action="store_true", help="validate only, write nothing")
    ap.add_argument("--skip-invalid", action="store_true", help="import the valid people anyway")
    ap.add_argument("--database-url", default=None)
    ap.add_argument("--created-by", default="import", help="shown as the console profile owner")
    args = ap.parse_args(argv)

    today = datetime.now(UTC).astimezone(IST).date()
    text = args.file.read_text(encoding="utf-8-sig")
    plan = parse(text, today, _resolver())  # type: ignore[arg-type]

    for e in plan.errors:
        print(f"ERROR   {e}")
    for w in plan.warnings:
        print(f"WARNING {w}")
    consented = plan.consented()
    print(
        f"\nrows read: {plan.rows}; rows with errors: {len(plan.error_rows)}; "
        f"rows without consent (skipped): {plan.rows_without_consent}; "
        f"duplicate rows: {plan.duplicate_rows}"
    )
    print(
        f"people valid: {len(plan.persons)} ({len(consented)} with consent, "
        f"{len(plan.withdrawn())} without); events: {sum(len(p.events) for p in consented)}"
    )
    eligible = sum(p.eligible[0] for p in consented)
    print(f"training-eligible birth times (AA/A or documented): {eligible}/{len(consented)}")

    if plan.errors and not args.skip_invalid:
        print("\nnothing imported: fix the errors above (or use --skip-invalid)")
        return 1
    if args.dry_run:
        print("\ndry run: nothing written")
        return 0

    from db.session import session_scope

    with session_scope(args.database_url) as session:
        s = apply_plan(session, plan, args.created_by, today)
    print(
        f"\nimported: {s.people_created} new people, {s.people_existing} already present, "
        f"{s.events_created} new events, {s.events_existing} already present, "
        f"{s.consent_withdrawn} consents withdrawn"
    )
    if s.not_eligible:
        print(
            "not used for training (time accuracy): "
            + ", ".join(f"{k} {v}" for k, v in sorted(s.not_eligible.items()))
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
