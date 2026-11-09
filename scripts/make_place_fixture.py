#!/usr/bin/env python3
"""Cut a small place-index fixture for CI from the full index.

    uv run python scripts/make_place_fixture.py

Keeps the top hits for a fixed list of queries (English and Hindi) so
tests/unit/test_geo_places.py runs without the 800 MB GeoNames download.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.geo import DEFAULT_INDEX_PATH, PlaceIndex  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "places_sample.jsonl.gz"
QUERIES = (
    "Lucknow",
    "Mumbai",
    "Bombay",
    "Chennai",
    "Madras",
    "Kolkata",
    "Calcutta",
    "Kathmandu",
    "New York",
    "Delhi",
    "Varanasi",
    "Banaras",
    "Navi Mumbai",
    "York",
    "लखनऊ",
    "मुंबई",
)


def main() -> int:
    """Write the fixture."""
    idx = PlaceIndex(DEFAULT_INDEX_PATH)
    keep: set[int] = set()
    for q in QUERIES:
        keep |= {r.geoname_id for r in idx.search(q, limit=8)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with (
        gzip.open(DEFAULT_INDEX_PATH, "rt", encoding="utf-8") as src,
        OUT.open("wb") as raw,
        gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as dst,
    ):
        header = json.loads(src.readline())
        countries = set()
        lines = []
        for line in src:
            rec = json.loads(line)
            if rec["id"] in keep:
                lines.append(line)
                countries.add(rec["cc"])
        header["admin1"] = {
            k: v for k, v in header["admin1"].items() if k.split(".")[0] in countries
        }
        header["countries"] = {k: v for k, v in header["countries"].items() if k in countries}
        dst.write((json.dumps(header, ensure_ascii=False, sort_keys=True) + "\n").encode())
        for line in lines:
            dst.write(line.encode())
    print(f"wrote {len(lines)} places to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
