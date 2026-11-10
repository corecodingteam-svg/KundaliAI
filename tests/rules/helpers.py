"""Synthetic charts for rule tests: a real chart with chosen longitudes,
with sign, house, nakshatra, dignity and combustion recomputed."""

from __future__ import annotations

from datetime import date, time

from engine.chart import build_chart, dignity, is_combust, placement, sign_of
from engine.models import BirthInput, BodyPosition, Chart, Planet

BASE = build_chart(
    BirthInput(
        local_date=date(1990, 5, 15),
        local_time=time(10, 30),
        tz_name="Asia/Kolkata",
        latitude=26.8467,
        longitude=80.9462,
    )
)


def synthetic(lagna: float | None = None, **lons: float) -> Chart:
    """BASE with planets moved to the given sidereal longitudes (degrees).
    Moving Rahu moves Ketu to the opposite point."""
    return synthetic_from(BASE, lagna, lons)


def synthetic_from(base: Chart, lagna: float | None, lons: dict[str, float]) -> Chart:
    """``base`` with planets moved (see :func:`synthetic`)."""
    lons = dict(lons)
    if "rahu" in lons and "ketu" not in lons:
        lons["ketu"] = (lons["rahu"] + 180.0) % 360.0
    current = {pp.planet.value: pp.longitude for pp in base.planets} | lons
    signs = {Planet(k): sign_of(v) for k, v in current.items()}
    sun = current["sun"]
    planets = []
    for pp in base.planets:
        lon = current[pp.planet.value]
        body = BodyPosition(
            planet=pp.planet,
            longitude=lon,
            latitude=pp.latitude,
            speed=pp.speed,
            retrograde=pp.retrograde,
        )
        combust, dist = is_combust(body, sun)
        planets.append(
            pp.model_copy(
                update={
                    **placement(lon, pp.house).model_dump(),
                    "dignity": dignity(pp.planet, lon, signs, base.settings),
                    "combust": combust,
                    "distance_from_sun": dist,
                }
            )
        )
    update: dict[str, object] = {"planets": tuple(planets)}
    if lagna is not None:
        update["lagna"] = placement(lagna, 1)
    return base.model_copy(update=update)


def sign_lon(sign: int, deg: float = 10.0) -> float:
    """Longitude of a degree within a sign (1 = Aries)."""
    return (sign - 1) * 30.0 + deg


def en(msgs: object) -> list[str]:
    """Reasons rendered in English (the rule layer returns i18n messages)."""
    from content.messages import render

    return [render(m, "en") for m in msgs]  # type: ignore[attr-defined]
