#!/usr/bin/env python3
"""Scaffold a new language: pack folder, template folder and metadata entry.

    uv run python scripts/new_language.py ta
    uv run python scripts/new_language.py ta --root /tmp/content   # elsewhere (tests)

Creates, without touching code:

* ``content/i18n/<code>/README.yaml``: an empty pack with a note for translators
  (every key falls back to English until translated);
* ``content/templates/<code>/README.yaml``: likewise for interpretation templates;
* an entry in ``content/i18n/languages.yaml`` (status ``scaffold``) with the
  native name, script, direction, font and numerals. Known codes (the 22
  scheduled Indian languages and Nepali/English) come pre-filled; for others
  pass ``--native-name``, ``--script``, ``--direction``, ``--font``.

The API serves the language immediately (English fallback, logged as missing
translations). Translate by copying keys from ``content/i18n/en/*.yaml`` into
files of the same names; check progress with ``scripts/i18n_check.py --lang <code>``.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CODE = re.compile(r"^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$")

PACK_NOTE = """\
# {english} ({native}) translation pack. Scaffolded by scripts/new_language.py.
#
# Copy keys from content/i18n/en/*.yaml into files with the same names here
# (names.yaml, core.yaml, rules.yaml, matching.yaml, console.yaml) and
# translate the values. Keep {{placeholders}} and ICU plural/select syntax.
# Missing keys fall back to English and are logged; nothing breaks.
# Glossary and rules: docs/LANGUAGES.md. Progress: scripts/i18n_check.py --lang {code}
{{}}
"""

TEMPLATE_NOTE = """\
# {english} ({native}) interpretation templates. Scaffolded by scripts/new_language.py.
#
# Copy content/templates/en/{{rules,frames,life_areas,periods}}.yaml here and
# translate every variant (at least 3 per entry). Keep the Jinja variables
# ({{{{ name }}}}, {{{{ planet }}}} ...) exactly; they are filled with names already
# translated through content/i18n. Missing templates fall back to English.
{{}}
"""


def scaffold(code: str, root: Path, meta_overrides: dict[str, str]) -> list[Path]:
    """Create files; returns the paths written (existing files are kept)."""
    if not CODE.match(code):
        raise SystemExit(f"not a BCP-47 language code: {code!r}")
    meta_path = root / "i18n" / "languages.yaml"
    meta = yaml.safe_load(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    meta = meta or {"version": 1, "languages": {}}
    entry = dict(meta["languages"].get(code) or {})
    entry.setdefault("native_name", code)
    entry.setdefault("english_name", code)
    entry.setdefault("script", "Latn")
    entry.setdefault("direction", "ltr")
    entry.setdefault("font", "Noto Sans")
    entry.setdefault("numerals", "latn")
    entry.setdefault("native_numerals", entry["numerals"])
    entry.setdefault("babel", code.replace("-", "_"))
    entry.update({k: v for k, v in meta_overrides.items() if v})
    if entry.get("status") in (None, "planned"):
        entry["status"] = "scaffold"
    meta["languages"][code] = entry

    written: list[Path] = []
    fmt = {"code": code, "english": entry["english_name"], "native": entry["native_name"]}
    for folder, note in (
        (root / "i18n" / code, PACK_NOTE),
        (root / "templates" / code, TEMPLATE_NOTE),
    ):
        folder.mkdir(parents=True, exist_ok=True)
        readme = folder / "README.yaml"
        if not readme.exists():
            readme.write_text(note.format(**fmt), encoding="utf-8")
            written.append(readme)
    _write_meta(meta_path, meta, code, entry)
    written.append(meta_path)
    return written


def _write_meta(path: Path, meta: dict[str, object], code: str, entry: dict[str, str]) -> None:
    """Update one entry in place, keeping the file's comments and layout."""
    flow = yaml.safe_dump({code: entry}, allow_unicode=True, default_flow_style=None, width=400)
    line = "  " + flow.strip().replace("\n", " ")
    line = re.sub(rf"^  {re.escape(code)}:\s*", f"  {code}: ", line)
    if path.exists():
        text = path.read_text(encoding="utf-8")
        pattern = re.compile(rf"^  {re.escape(code)}:.*$", re.MULTILINE)
        if pattern.search(text):
            text = pattern.sub(lambda _: line, text)
        else:
            text = text.rstrip("\n") + "\n" + line + "\n"
        path.write_text(text, encoding="utf-8")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(meta, allow_unicode=True, sort_keys=False), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("code", help="BCP-47 code, e.g. ta, bn, ur, mni-Mtei")
    ap.add_argument("--root", type=Path, default=ROOT / "content", help="content folder")
    ap.add_argument("--native-name")
    ap.add_argument("--english-name")
    ap.add_argument("--script", help="ISO 15924, e.g. Taml, Arab")
    ap.add_argument("--direction", choices=["ltr", "rtl"])
    ap.add_argument("--font", help="Noto family, e.g. Noto Sans Tamil")
    ap.add_argument("--numerals", help="CLDR numbering system for native digits, e.g. taml")
    args = ap.parse_args(argv)
    overrides = {
        "native_name": args.native_name,
        "english_name": args.english_name,
        "script": args.script,
        "direction": args.direction,
        "font": args.font,
        "native_numerals": args.numerals,
    }
    for p in scaffold(args.code, args.root, overrides):
        print(f"wrote {p}")
    print(f"next: translate, then run scripts/i18n_check.py --lang {args.code}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
