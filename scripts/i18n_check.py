#!/usr/bin/env python3
"""Translation report and CI gate.

    uv run python scripts/i18n_check.py              # all languages, CI gate
    uv run python scripts/i18n_check.py --lang ta    # one language, full lists
    uv run python scripts/i18n_check.py --json out.json

For every language pack it lists missing and extra keys (versus English),
untranslated strings, ICU arguments that differ from English, template
problems (syntax, unknown variables, fewer than 3 variants, entries missing
versus English) and banned phrases.

Exit 1 when any language has extra keys, broken ICU or templates, argument
mismatches or banned phrases; for *launched* languages (en, hi) also when any
key or template is missing. Other languages may be partial: they fall back to
English at runtime.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from content.checks import check_language, languages  # noqa: E402
from content.i18n import Catalog  # noqa: E402
from content.templates import TemplateStore  # noqa: E402

SHOW = 15


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--lang", help="check one language and print every finding")
    ap.add_argument("--json", type=Path, help="write the full report as JSON")
    args = ap.parse_args(argv)

    cat, store = Catalog(), TemplateStore()
    store._i18n = cat
    langs = [args.lang] if args.lang else languages(cat, store)
    failed = False
    report = {}
    total_en = len(cat.pack("en"))
    for lang in langs:
        rep = check_language(lang, cat, store)
        report[lang] = asdict(rep)
        strict = cat.info(lang).status == "launched"
        errors = rep.errors(strict=strict)
        failed |= bool(errors)
        have = total_en - len(rep.missing)
        print(
            f"[{lang}] {cat.info(lang).english_name} ({cat.info(lang).status}): "
            f"{have}/{total_en} keys, {len(rep.missing)} missing, {len(rep.extra)} extra, "
            f"{len(rep.untranslated)} untranslated, {len(rep.template_missing)} templates missing, "
            f"{len(errors)} errors"
        )
        limit = None if args.lang else SHOW
        for title, items in (
            ("errors", errors),
            ("missing", rep.missing if not strict else []),
            ("untranslated (same as English)", rep.untranslated),
        ):
            if items:
                print(f"  {title}:")
                for item in items[:limit]:
                    print(f"    - {item}")
                if limit and len(items) > limit:
                    print(f"    ... {len(items) - limit} more (use --lang {lang})")
    if cat.unreadable:  # the runtime skips a broken file; the check must not
        failed = True
        print("  unreadable packs (YAML errors): " + ", ".join(sorted(set(cat.unreadable))))
    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FAILED" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
