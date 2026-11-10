#!/usr/bin/env python3
"""Build the offline place-search index used by ``engine/geo.py``.

Reads the GeoNames files fetched by ``scripts/fetch_data.py`` and writes
``data/places/places_index.jsonl.gz``::

    uv run python scripts/build_place_index.py                 # en + hi
    uv run python scripts/build_place_index.py --langs en,hi,ta,bn

Adding a language later = rerun with more ``--langs`` (no code change).
Untagged GeoNames alternate names (language "") are also indexed for search,
since many Latin transliterations carry no language code.

Output format (gzip JSON lines, sorted, deterministic):
  line 1: {"format": 1, "languages": [...], "admin1": {"IN.36": {"en": ..., "hi": ...}},
           "countries": {"IN": {"en": "India", "hi": "भारत"}}}
  then one object per place:
          {"id", "name", "names": [aliases], "display": {lang: name},
           "a1", "cc", "lat", "lng", "pop", "tz"}
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

INDEX_FORMAT = 1
ROOT = Path(__file__).resolve().parent.parent
OVERRIDES = ROOT / "content" / "places" / "display_overrides.tsv"


@dataclass
class AltNames:
    """Alternate names for one geoname, grouped by language."""

    by_lang: dict[str, list[tuple[int, int, str]]] = field(
        default_factory=lambda: defaultdict(list)
    )

    def add(self, lang: str, name: str, preferred: bool, short: bool, alt_id: int) -> None:
        # Lower score = better display candidate. Ties go to the most recently
        # added name (GeoNames rarely flags outdated names as historic, e.g.
        # Hindi "बम्बई" vs "मुंबई" for Mumbai).
        score = (0 if preferred else 2) + (0 if short else 1)
        self.by_lang[lang].append((score, -alt_id, name))

    def best(self, lang: str) -> str | None:
        cands = self.by_lang.get(lang)
        return min(cands)[2] if cands else None

    def all_names(self) -> set[str]:
        return {n for cands in self.by_lang.values() for _, _, n in cands}


def read_cities(path: Path) -> list[list[str]]:
    """cities500.txt rows."""
    with path.open(encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f if line.strip()]


def read_admin1(path: Path) -> dict[str, tuple[str, int]]:
    """admin1 code -> (English name, geonameid)."""
    out: dict[str, tuple[str, int]] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            code, name, _ascii, gid = line.rstrip("\n").split("\t")
            out[code] = (name, int(gid))
    return out


def read_countries(path: Path) -> dict[str, tuple[str, int]]:
    """ISO country code -> (English name, geonameid)."""
    out: dict[str, tuple[str, int]] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            cols = line.rstrip("\n").split("\t")
            out[cols[0]] = (cols[4], int(cols[16]))
    return out


def read_alternate_names(
    path: Path, wanted_ids: set[int], search_langs: set[str], display_langs: set[str]
) -> dict[int, AltNames]:
    """Stream alternateNamesV2.txt keeping only wanted ids and languages."""
    out: dict[int, AltNames] = defaultdict(AltNames)
    keep_langs = search_langs | display_langs
    with path.open(encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            cols = line.rstrip("\n").split("\t")
            # alternateNameId, geonameid, isolanguage, name, isPreferred, isShort,
            # isColloquial, isHistoric, from, to
            lang = cols[2]
            if lang not in keep_langs:
                continue
            gid = int(cols[1])
            if gid not in wanted_ids:
                continue
            if cols[6] == "1":  # colloquial ("Big Apple"): skip
                continue
            historic = cols[7] == "1"
            # Historic names (e.g. Bombay, Calcutta) stay searchable, never displayed.
            out[gid].add(
                lang if not historic else f"{lang}~historic",
                cols[3],
                cols[4] == "1",
                cols[5] == "1",
                int(cols[0]),
            )
            if n % 2_000_000 == 0:
                print(f"  ... {n:,} alternate-name rows", file=sys.stderr)
    return out


def read_overrides(path: Path) -> dict[tuple[str, str], str]:
    """Hand-curated display names: TSV of id, lang, name[, reason] ('#' comments).
    ``id`` is a geonameid or ``admin1:<CC.code>``."""
    out: dict[tuple[str, str], str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                gid, lang, name = line.split("\t")[:3]
                out[(gid.strip(), lang.strip())] = unicodedata.normalize("NFC", name.strip())
    return out


def localized(alt: AltNames | None, langs: list[str], english: str) -> dict[str, str]:
    """Best display name per language (English falls back to the GeoNames name)."""
    names: dict[str, str] = {"en": english}
    if alt is not None:
        for lang in langs:
            best = alt.best(lang)
            if best and lang != "en":
                names[lang] = best
    return names


def build(geonames: Path, out_path: Path, langs: list[str]) -> int:
    """Build the index; returns the number of places written."""
    print("reading cities500 ...", file=sys.stderr)
    cities = read_cities(geonames / "cities500.txt")
    admin1 = read_admin1(geonames / "admin1CodesASCII.txt")
    countries = read_countries(geonames / "countryInfo.txt")

    wanted = {int(c[0]) for c in cities}
    wanted |= {gid for _, gid in admin1.values()} | {gid for _, gid in countries.values()}
    search_langs = set(langs) | {""}
    search_langs |= {f"{lang}~historic" for lang in search_langs}
    print("streaming alternateNamesV2 (this takes a minute) ...", file=sys.stderr)
    alts = read_alternate_names(geonames / "alternateNamesV2.txt", wanted, search_langs, set(langs))
    overrides = read_overrides(OVERRIDES)

    header = {
        "format": INDEX_FORMAT,
        "languages": langs,
        "admin1": {
            code: localized(alts.get(gid), langs, name)
            | {lang: n for (o_id, lang), n in overrides.items() if o_id == f"admin1:{code}"}
            for code, (name, gid) in sorted(admin1.items())
        },
        "countries": {
            cc: localized(alts.get(gid), langs, name)
            for cc, (name, gid) in sorted(countries.items())
        },
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".tmp")
    count = 0
    # mtime=0 keeps the gzip output byte-identical between builds.
    with (
        tmp.open("wb") as raw,
        gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz,
    ):
        gz.write((json.dumps(header, ensure_ascii=False, sort_keys=True) + "\n").encode())
        for c in sorted(cities, key=lambda r: int(r[0])):
            gid = int(c[0])
            alt = alts.get(gid)
            own = {lang: n for (o_id, lang), n in overrides.items() if o_id == str(gid)}
            names = {c[1], c[2]} | (alt.all_names() if alt else set()) | set(own.values())
            display = localized(alt, langs, c[1])
            display.update(own)
            rec = {
                "id": gid,
                "name": c[1],
                "names": sorted(n for n in names if n),
                "display": display,
                "a1": c[10] or None,
                "cc": c[8],
                "lat": float(c[4]),
                "lng": float(c[5]),
                "pop": int(c[14] or 0),
                "tz": c[17],
            }
            gz.write((json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n").encode())
            count += 1
    tmp.replace(out_path)
    return count


def main(argv: list[str] | None = None) -> int:
    """Entry point."""
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--geonames-dir", type=Path, default=ROOT / "data" / "geonames")
    p.add_argument("--out", type=Path, default=ROOT / "data" / "places" / "places_index.jsonl.gz")
    p.add_argument("--langs", default="en,hi", help="comma-separated ISO 639-1 codes")
    args = p.parse_args(argv)
    langs = [s.strip() for s in args.langs.split(",") if s.strip()]
    if "en" not in langs:
        langs.insert(0, "en")
    n = build(args.geonames_dir, args.out, langs)
    size = args.out.stat().st_size / 1e6
    print(f"wrote {n:,} places to {args.out} ({size:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
