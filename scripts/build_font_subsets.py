#!/usr/bin/env python3
"""Build the font subsets embedded in chart SVGs (render/fonts/).

    uv run python scripts/build_font_subsets.py          # download + build
    uv run python scripts/build_font_subsets.py --check  # fail if stale

Downloads Noto Sans and Noto Sans Devanagari (SIL Open Font License) into
data/fonts/ (git-ignored), then keeps only the glyphs chart images use: the
characters of every chart label in each language pack whose metadata names
that font (planet abbreviations, sign abbreviations, varga names, markers,
legend), plus digits and degree/minute signs. Shaping features (GSUB/GPOS)
are kept so Devanagari conjuncts and vowel signs render correctly. Output is
WOFF (zlib), committed with ``manifest.json`` (characters, hashes).

Adding a script later (e.g. Tamil): add its Noto font URL to FONTS, set the
language's ``font`` in languages.yaml, run this script. fontTools is a
dev-only dependency; nothing here runs in the API.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from content.i18n import Catalog  # noqa: E402

OUT = ROOT / "render" / "fonts"
CACHE = ROOT / "data" / "fonts"
BASE_URL = "https://github.com/notofonts/notofonts.github.io/raw/main/fonts"
FONTS = {
    "Noto Sans": ("NotoSans-Regular.ttf", f"{BASE_URL}/NotoSans/hinted/ttf/NotoSans-Regular.ttf"),
    "Noto Sans Devanagari": (
        "NotoSansDevanagari-Regular.ttf",
        f"{BASE_URL}/NotoSansDevanagari/hinted/ttf/NotoSansDevanagari-Regular.ttf",
    ),
}
LATIN_FONT = "Noto Sans"  # Latin labels (English and other Latin-script languages)
SYMBOLS_FILE = "NotoSans-Symbols.woff"
CHART_KEYS = ("planet_abbr.", "sign_abbr.", "chart.", "planet.lagna")
NOT_DRAWN = ("chart.aria", "chart.style")  # accessibility text only, never drawn
ALWAYS = "0123456789°'\" .,:·-–+−()/D"
_PLACEHOLDER = re.compile(r"\{[^}]*\}")


def file_name(family: str) -> str:
    return family.replace(" ", "") + ".woff"


def chart_labels(cat: Catalog, lang: str) -> list[str]:
    """Every label a chart image can draw in ``lang`` (ICU placeholders removed)."""
    pack = cat.pack(lang)
    return [
        _PLACEHOLDER.sub("", v)
        for k, v in sorted(pack.items())
        if k.startswith(CHART_KEYS) and not k.startswith(NOT_DRAWN)
    ]


def _words(labels: list[str], family: str) -> list[str]:
    """Words a family must shape: non-Latin words go to the script font,
    Latin characters (digits, symbols, Latin labels) to Noto Sans."""
    words: set[str] = set()
    for label in labels:
        for w in label.split():
            latin = "".join(c for c in w if c.isascii() or c in ALWAYS)
            other = "".join(c for c in w if not (c.isascii() or c in ALWAYS))
            if family == LATIN_FONT and latin:
                words.add(latin)
            elif family != LATIN_FONT and other:
                words.add(other)
    return sorted(words)


def words_by_family(cat: Catalog) -> dict[str, list[str]]:
    """Words to shape per font family, from every language using it."""
    out: dict[str, set[str]] = {f: set() for f in FONTS}
    out[LATIN_FONT].add(ALWAYS.replace(" ", ""))
    for code in sorted(p.name for p in cat.root.iterdir() if p.is_dir()):
        family = cat.info(code).font
        labels = chart_labels(cat, code)
        out[LATIN_FONT] |= set(_words(labels, LATIN_FONT))
        if family in FONTS and family != LATIN_FONT:
            out[family] |= set(_words(labels, family))
    return {f: sorted(ws) for f, ws in out.items()}


def characters(cat: Catalog) -> dict[str, str]:
    """Characters needed per font family."""
    return {f: "".join(sorted(set("".join(ws)))) for f, ws in words_by_family(cat).items()}


def _download(family: str) -> Path:
    name, url = FONTS[family]
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        print(f"downloading {name} ...")
        with urllib.request.urlopen(url, timeout=60) as r:
            path.write_bytes(r.read())
    return path


def _options(closure: bool, shaping: bool) -> object:
    from fontTools import subset as ft_subset

    opts = ft_subset.Options()
    opts.flavor = "woff"
    # Script fonts keep every shaping feature (conjuncts, vowel signs, marks);
    # Latin chart labels need none (no kerning in short cell labels).
    opts.layout_features = ["*"] if shaping else []
    if not shaping:
        opts.drop_tables += ["GSUB", "GPOS", "GDEF"]
    opts.layout_closure = closure
    opts.name_IDs = [1, 2, 4, 6]  # family / full / PostScript names
    opts.notdef_outline = True
    opts.hinting = False
    return opts


def subset(family: str, words: list[str], flavor: str | None = "woff") -> bytes:
    """Keep the glyphs each word can need: layout closure per word (only
    conjuncts that occur inside one of our words), then one subset with
    exactly those glyphs. Much smaller than closure over the whole set."""
    from fontTools import subset as ft_subset
    from fontTools.ttLib import TTFont

    shaping = family != LATIN_FONT
    src = _download(family).read_bytes()
    glyphs: set[str] = set()
    for w in words:
        f = TTFont(io.BytesIO(src))
        sub = ft_subset.Subsetter(_options(True, shaping))
        sub.populate(text=w)
        sub.subset(f)
        glyphs |= set(f.getGlyphOrder())
    font = TTFont(io.BytesIO(src))
    sub = ft_subset.Subsetter(_options(False, shaping))
    sub.populate(glyphs=sorted(glyphs), text="".join(words) + " ")  # space: drawn as outlines too
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = flavor
    font.save(buf)
    return buf.getvalue()


def build() -> dict[str, bytes]:
    cat = Catalog()
    chars = characters(cat)
    words = words_by_family(cat)
    files: dict[str, bytes] = {}
    manifest = {}
    for family, cs in chars.items():
        data = subset(family, words[family])
        files[file_name(family)] = data
        # Same glyphs as TTF: HarfBuzz shapes and outlines text for PNG export.
        files[file_name(family).replace(".woff", ".ttf")] = subset(family, words[family], None)
        manifest[family] = {
            "file": file_name(family),
            "ttf": file_name(family).replace(".woff", ".ttf"),
            "characters": cs,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "licence": "SIL Open Font License 1.1 (Noto fonts)",
        }
    # Digits and symbols only, embedded as "Noto Sans" next to a script font
    # (keeps non-Latin charts small).
    data = subset(LATIN_FONT, [ALWAYS.replace(" ", "")])
    files[SYMBOLS_FILE] = data
    files[SYMBOLS_FILE.replace(".woff", ".ttf")] = subset(
        LATIN_FONT, [ALWAYS.replace(" ", "")], None
    )
    manifest["Noto Sans (symbols)"] = {
        "file": SYMBOLS_FILE,
        "ttf": SYMBOLS_FILE.replace(".woff", ".ttf"),
        "characters": "".join(sorted(set(ALWAYS.replace(" ", "")))),
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "licence": "SIL Open Font License 1.1 (Noto fonts)",
    }
    files["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    return files


def stale() -> list[str]:
    """Families whose committed character set differs from what packs need."""
    path = OUT / "manifest.json"
    if not path.exists():
        return ["manifest.json"]
    current = json.loads(path.read_text(encoding="utf-8"))
    need = characters(Catalog())
    return [f for f, cs in need.items() if current.get(f, {}).get("characters") != cs]


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--check", action="store_true", help="fail if the subsets miss characters")
    args = ap.parse_args(argv)
    if args.check:
        bad = stale()
        for f in bad:
            print(f"{f}: font subset is stale; run scripts/build_font_subsets.py", file=sys.stderr)
        return 1 if bad else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in build().items():
        (OUT / name).write_bytes(data)
        print(f"wrote render/fonts/{name} ({len(data):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
