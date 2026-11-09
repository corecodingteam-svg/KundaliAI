"""Swiss Ephemeris wrapper: sidereal positions, ayanamsa, nodes, Lagna, houses.

pyswisseph keeps global state (ephemeris path, sidereal mode), so every call
that depends on it runs under one lock; this keeps results correct when the
API serves different ayanamsas from several threads.

Positions are geocentric, apparent (light-time + aberration), sidereal
(``SEFLG_SIDEREAL``). Swiss Ephemeris ``.se1`` files are required: if they are
missing pyswisseph silently falls back to the Moshier model, so we check the
returned flags and raise instead (accuracy guarantee for golden tests).
"""

from __future__ import annotations

import threading
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import swisseph as swe

from engine.models import Ayanamsa, BodyPosition, HouseSystem, NodeType, Planet

DEFAULT_EPHE_PATH = Path(__file__).resolve().parent.parent / "data" / "ephe"
REQUIRED_FILES = ("sepl_18.se1", "semo_18.se1")

AYANAMSA_MODES: dict[Ayanamsa, int] = {
    Ayanamsa.LAHIRI: swe.SIDM_LAHIRI,
    Ayanamsa.RAMAN: swe.SIDM_RAMAN,
    Ayanamsa.KP: swe.SIDM_KRISHNAMURTI,
    Ayanamsa.TRUE_CHITRA: swe.SIDM_TRUE_CITRA,
}

_BODY_IDS: dict[Planet, int] = {
    Planet.SUN: swe.SUN,
    Planet.MOON: swe.MOON,
    Planet.MARS: swe.MARS,
    Planet.MERCURY: swe.MERCURY,
    Planet.JUPITER: swe.JUPITER,
    Planet.VENUS: swe.VENUS,
    Planet.SATURN: swe.SATURN,
    Planet.URANUS: swe.URANUS,
    Planet.NEPTUNE: swe.NEPTUNE,
    Planet.PLUTO: swe.PLUTO,
}
_CORE = (
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.MERCURY,
    Planet.JUPITER,
    Planet.VENUS,
    Planet.SATURN,
)
_OUTER = (Planet.URANUS, Planet.NEPTUNE, Planet.PLUTO)

_FLAGS = swe.FLG_SWIEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL

_lock = threading.RLock()
_ephe_path: Path | None = None
_thread_state = threading.local()


class EphemerisError(RuntimeError):
    """Swiss Ephemeris files missing or calculation failed."""


def set_ephemeris_path(path: Path = DEFAULT_EPHE_PATH) -> None:
    """Point Swiss Ephemeris at a directory of ``.se1`` files (validated)."""
    global _ephe_path  # noqa: PLW0603
    missing = [f for f in REQUIRED_FILES if not (path / f).is_file()]
    if missing:
        raise EphemerisError(
            f"Swiss Ephemeris files missing in {path}: {', '.join(missing)}. "
            "Run scripts/fetch_data.py."
        )
    with _lock:
        _ephe_path = path
        swe.set_ephe_path(str(path))
        _thread_state.path = path


def _ensure_ready(ayanamsa: Ayanamsa) -> None:
    """Initialise the path for this thread and select the sidereal mode (call under lock).

    Swiss Ephemeris keeps its settings in **thread-local storage** when built
    with TLS (the Linux build of pyswisseph is), so a path set in one thread is
    invisible to others and they silently fall back to Moshier. Every thread
    therefore sets the path on first use.
    """
    if _ephe_path is None:
        set_ephemeris_path()
    if getattr(_thread_state, "path", None) != _ephe_path:
        swe.set_ephe_path(str(_ephe_path))
        _thread_state.path = _ephe_path
    swe.set_sid_mode(AYANAMSA_MODES[ayanamsa], 0, 0)


def norm360(x: float) -> float:
    """Normalise an angle to [0, 360)."""
    x = x % 360.0
    return 0.0 if x >= 360.0 else x  # guard against -1e-17 % 360 == 360.0


def ayanamsa_value(jd_ut: float, ayanamsa: Ayanamsa = Ayanamsa.LAHIRI) -> float:
    """Ayanamsa in degrees at ``jd_ut`` (mean, without nutation)."""
    with _lock:
        _ensure_ready(ayanamsa)
        _flags, value = swe.get_ayanamsa_ex_ut(jd_ut, swe.FLG_SWIEPH | swe.FLG_NONUT)
    return float(value)


def _calc(jd_ut: float, planet: Planet, body_id: int, *, require_file: bool) -> BodyPosition:
    try:
        xx, ret = swe.calc_ut(jd_ut, body_id, _FLAGS)
    except swe.Error as exc:
        raise EphemerisError(f"{planet}: {exc}") from exc
    if require_file and not ret & swe.FLG_SWIEPH:
        raise EphemerisError(
            f"{planet}: Swiss Ephemeris file not used (flags={ret}); check the date is "
            "within 1800-2399 CE and the .se1 files are present"
        )
    lon, lat, _dist, speed = float(xx[0]), float(xx[1]), float(xx[2]), float(xx[3])
    return BodyPosition(
        planet=planet, longitude=norm360(lon), latitude=lat, speed=speed, retrograde=speed < 0
    )


def planet_positions(
    jd_ut: float,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
    node_type: NodeType = NodeType.MEAN,
    include_outer: bool = False,
) -> dict[Planet, BodyPosition]:
    """Sidereal positions of the nine grahas (+ Uranus, Neptune, Pluto if asked).

    Rahu is the mean or true ascending node; Ketu is Rahu + 180° with the
    latitude mirrored and the same speed. A body is retrograde when its
    longitude speed is negative (the mean node always is).
    """
    out: dict[Planet, BodyPosition] = {}
    with _lock:
        _ensure_ready(ayanamsa)
        for p in _CORE:
            out[p] = _calc(jd_ut, p, _BODY_IDS[p], require_file=True)
        node_id = swe.MEAN_NODE if node_type is NodeType.MEAN else swe.TRUE_NODE
        rahu = _calc(jd_ut, Planet.RAHU, node_id, require_file=False)
        out[Planet.RAHU] = rahu
        out[Planet.KETU] = BodyPosition(
            planet=Planet.KETU,
            longitude=norm360(rahu.longitude + 180.0),
            latitude=-rahu.latitude,
            speed=rahu.speed,
            retrograde=rahu.retrograde,
        )
        if include_outer:
            for p in _OUTER:
                out[p] = _calc(jd_ut, p, _BODY_IDS[p], require_file=True)
    return out


@dataclass(frozen=True, slots=True)
class HouseFrame:
    """Lagna plus 12 house beginnings (sandhi) and middles (madhya), sidereal."""

    ascendant: float
    starts: tuple[float, ...]
    madhyas: tuple[float, ...]


def houses(
    jd_ut: float,
    latitude: float,
    longitude: float,
    ayanamsa: Ayanamsa = Ayanamsa.LAHIRI,
    house_system: HouseSystem = HouseSystem.WHOLE_SIGN,
) -> HouseFrame:
    """Sidereal Lagna and house frame.

    * ``whole_sign``: house n = n-th sign from the Lagna sign; start = 0° of the
      sign, madhya = 15°.
    * ``equal``: Parashari equal bhavas; the Lagna degree is the madhya of
      house 1 and every madhya is 30° further; sandhis lie 15° either side.
    * ``sripati``: Porphyry trisection of each quadrant gives the bhava
      madhyas (Asc, MC, Desc, IC are madhyas of 1, 10, 7, 4); sandhis are the
      midpoints between consecutive madhyas (Swiss Ephemeris 'S').
    """
    with _lock:
        _ensure_ready(ayanamsa)
        try:
            cusps, ascmc = swe.houses_ex(jd_ut, latitude, longitude, b"O", swe.FLG_SIDEREAL)
        except swe.Error as exc:
            raise EphemerisError(f"houses: {exc}") from exc
    asc = norm360(float(ascmc[0]))

    if house_system is HouseSystem.WHOLE_SIGN:
        first = (asc // 30.0) * 30.0
        starts = tuple(norm360(first + 30.0 * i) for i in range(12))
        madhyas = tuple(norm360(s + 15.0) for s in starts)
    elif house_system is HouseSystem.EQUAL:
        madhyas = tuple(norm360(asc + 30.0 * i) for i in range(12))
        starts = tuple(norm360(m - 15.0) for m in madhyas)
    else:
        madhyas = tuple(norm360(float(c)) for c in cusps[:12])
        starts = tuple(
            norm360(madhyas[i - 1] + ((madhyas[i] - madhyas[i - 1]) % 360.0) / 2.0)
            for i in range(12)
        )
    return HouseFrame(ascendant=asc, starts=starts, madhyas=madhyas)


# ---------------------------------------------------------------- raw session access

# Standard atmosphere for refraction (fixed so results are deterministic).
_PRESSURE_HPA = 1013.25
_TEMPERATURE_C = 15.0

RISE_FLAGS: dict[str, int] = {
    # Upper limb touching the horizon, with refraction (civil/almanac sunrise).
    "upper_limb": 0,
    # Disc centre on the horizon, with refraction.
    "disc_center": swe.BIT_DISC_CENTER,
    # Traditional Hindu rising: disc centre, no refraction, ecliptic latitude ignored.
    "hindu": swe.BIT_HINDU_RISING,
}


class Session:
    """Raw Swiss Ephemeris access while holding the ephemeris lock.

    Obtain only via :func:`session`, which sets this thread's ephemeris path
    (TLS-safe) and the sidereal mode first. Use it for tight loops (panchang
    root finding, transit scans) to avoid re-locking per call.
    """

    def __init__(self, ayanamsa: Ayanamsa) -> None:
        self.ayanamsa = ayanamsa

    def sidereal(
        self, jd_ut: float, planet: Planet, node_type: NodeType = NodeType.MEAN
    ) -> BodyPosition:
        """Sidereal position of one body (Ketu derived from Rahu)."""
        if planet in (Planet.RAHU, Planet.KETU):
            node_id = swe.MEAN_NODE if node_type is NodeType.MEAN else swe.TRUE_NODE
            rahu = _calc(jd_ut, Planet.RAHU, node_id, require_file=False)
            if planet is Planet.RAHU:
                return rahu
            return BodyPosition(
                planet=Planet.KETU,
                longitude=norm360(rahu.longitude + 180.0),
                latitude=-rahu.latitude,
                speed=rahu.speed,
                retrograde=rahu.retrograde,
            )
        return _calc(jd_ut, planet, _BODY_IDS[planet], require_file=True)

    def rise_set(
        self,
        jd_start: float,
        planet: Planet,
        event: str,
        latitude: float,
        longitude: float,
        definition: str = "upper_limb",
    ) -> float | None:
        """JD (UT) of the next rise or set of the Sun/Moon after ``jd_start``;
        None if the body does not rise/set (polar day/night)."""
        rsmi = (swe.CALC_RISE if event == "rise" else swe.CALC_SET) | RISE_FLAGS[definition]
        try:
            res, tret = swe.rise_trans(
                jd_start,
                _BODY_IDS[planet],
                rsmi,
                (longitude, latitude, 0.0),
                _PRESSURE_HPA,
                _TEMPERATURE_C,
            )
        except swe.Error as exc:
            raise EphemerisError(f"rise_trans: {exc}") from exc
        return None if res != 0 else float(tret[0])

    def next_solar_eclipse(self, jd_start: float) -> tuple[int, float]:
        """(type flags, JD of global maximum) of the next solar eclipse."""
        res, tret = swe.sol_eclipse_when_glob(jd_start, swe.FLG_SWIEPH, 0, False)
        return int(res), float(tret[0])

    def next_lunar_eclipse(self, jd_start: float) -> tuple[int, float]:
        """(type flags, JD of maximum) of the next lunar eclipse."""
        res, tret = swe.lun_eclipse_when(jd_start, swe.FLG_SWIEPH, 0, False)
        return int(res), float(tret[0])


@contextmanager
def session(ayanamsa: Ayanamsa = Ayanamsa.LAHIRI) -> Iterator[Session]:
    """Hold the ephemeris lock for a batch of raw calls (thread-safe)."""
    with _lock:
        _ensure_ready(ayanamsa)
        yield Session(ayanamsa)
