#!/usr/bin/env python3
"""Build data/places/districts.json.gz from GeoNames cities500 (for the
training pipeline's place rounding, learning/geo_round.py).

    uv run python scripts/build_district_index.py

District = country.admin1.admin2; places without admin2 fall back to
country.admin1. Centroid = population-weighted mean of the district's places.
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "geonames" / "cities500.txt"
OUT = ROOT / "data" / "places" / "districts.json.gz"


def build(src: Path) -> dict[str, list[list[object]]]:
    sums: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])
    places: list[tuple[float, float, str]] = []
    with src.open(encoding="utf-8") as f:
        for line in f:
            c = line.rstrip("\n").split("\t")
            lat, lng = float(c[4]), float(c[5])
            key = ".".join(x for x in (c[8], c[10], c[11]) if x)
            w = max(float(c[14] or 0), 1.0)
            s = sums[key]
            s[0] += lat * w
            s[1] += lng * w
            s[2] += w
            places.append((round(lat, 4), round(lng, 4), key))
    keys = sorted(sums)
    idx = {k: i for i, k in enumerate(keys)}
    districts: list[list[object]] = [
        [k, round(sums[k][0] / sums[k][2], 4), round(sums[k][1] / sums[k][2], 4)] for k in keys
    ]
    points: list[list[object]] = [[la, lo, idx[k]] for la, lo, k in places]
    return {"districts": districts, "points": points}


def main() -> int:
    if not SRC.exists():
        print(f"{SRC} missing: run scripts/fetch_data.py first", file=sys.stderr)
        return 1
    data = build(SRC)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT, "wt", encoding="utf-8") as f:
        json.dump({"version": 1, **data}, f, separators=(",", ":"))
    print(f"wrote {OUT}: {len(data['districts'])} districts, {len(data['points'])} places")
    return 0


if __name__ == "__main__":
    sys.exit(main())
