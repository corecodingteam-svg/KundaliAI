"""Pseudonymisation of birth places: round to the district centroid.

The district index (``data/places/districts.json.gz``, built by
``scripts/build_district_index.py`` from GeoNames cities500) lists every
populated place with its GeoNames second-level division (district) and the
population-weighted centroid of each district. A birth place is replaced by
the centroid of the district of its nearest indexed place.

Without the index (CI, or a place more than ``MAX_KM`` from any indexed
place) the place is snapped to the centre of a 0.25° grid cell (~28 km),
which is about district size in India. The method used is recorded.
"""

from __future__ import annotations

import gzip
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

DEFAULT_PATH = Path("data/places/districts.json.gz")
GRID_DEG = 0.25
MAX_KM = 50.0
EARTH_KM = 6371.0


@dataclass(frozen=True)
class Rounded:
    lat: float
    lng: float
    method: str  # district | grid


def grid_round(lat: float, lng: float, step: float = GRID_DEG) -> Rounded:
    """Centre of the grid cell containing the point."""

    def snap(x: float) -> float:
        return round((math.floor(x / step) + 0.5) * step, 4)

    return Rounded(snap(lat), snap(lng), "grid")


class DistrictIndex:
    """Nearest-place lookup -> district centroid (numpy, vectorised)."""

    def __init__(self, path: Path) -> None:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            data = json.load(f)
        self.centroids = np.asarray([(d[1], d[2]) for d in data["districts"]], dtype=np.float64)
        pts = np.asarray(data["points"], dtype=np.float64)
        self.lat = np.radians(pts[:, 0])
        self.lng = np.radians(pts[:, 1])
        self.district = pts[:, 2].astype(np.int64)

    def round(self, lat: float, lng: float) -> Rounded:
        la, lo = math.radians(lat), math.radians(lng)
        # equirectangular distance is accurate enough within ~100 km
        x = (self.lng - lo) * np.cos((self.lat + la) / 2)
        y = self.lat - la
        d2 = x * x + y * y
        i = int(np.argmin(d2))
        if math.sqrt(float(d2[i])) * EARTH_KM > MAX_KM:
            return grid_round(lat, lng)
        c = self.centroids[self.district[i]]
        return Rounded(round(float(c[0]), 4), round(float(c[1]), 4), "district")


def load_rounder(path: Path | None = None) -> DistrictIndex | None:
    p = path or DEFAULT_PATH
    return DistrictIndex(p) if p.exists() else None


def round_place(lat: float, lng: float, index: DistrictIndex | None) -> Rounded:
    return index.round(lat, lng) if index is not None else grid_round(lat, lng)
