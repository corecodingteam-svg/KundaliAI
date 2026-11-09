"""Divisional charts (vargas) D1-D60, Parashari methods (BPHS ch. 6-7).

Notation (0-based internally): ``s`` = sign index (Aries = 0), ``d`` = degree
within the sign, ``part`` = which of the N equal divisions of the sign the
longitude falls in. "Odd" signs are Aries, Gemini, ... (``s`` even, 0-based).
Movable (chara) signs: Aries, Cancer, Libra, Capricorn (``s % 3 == 0``);
fixed (sthira): ``s % 3 == 1``; dual (dvisvabhava): ``s % 3 == 2``.

Method choices and sources: docs/adr/0003-vargas-and-dashas.md.
"""

from __future__ import annotations

from collections.abc import Callable
from enum import StrEnum
from typing import Final

from engine.chart import sign_of
from engine.constants import SIGN_LORDS
from engine.ephemeris import norm360
from engine.models import Chart, Planet, VargaChart, VargaMethods, VargaPlacement, VargaPlanet

DIVISIONS: Final = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)

ARIES, TAURUS, GEMINI, CANCER, LEO, VIRGO = 0, 1, 2, 3, 4, 5
LIBRA, SCORPIO, SAGITTARIUS, CAPRICORN, AQUARIUS, PISCES = 6, 7, 8, 9, 10, 11


def _split(longitude: float, n: int) -> tuple[int, float, int]:
    """(sign index, degree in sign, part index 0..n-1). Multiplies before dividing
    so exact boundaries (e.g. 3°20' for D9) land in the next part."""
    lon = norm360(longitude)
    s = int(lon // 30.0)
    d = lon - 30.0 * s
    part = min(int(d * n // 30.0), n - 1)
    return s, d, part


def _is_odd(s: int) -> bool:
    return s % 2 == 0


def _modality(s: int) -> int:
    """0 movable, 1 fixed, 2 dual."""
    return s % 3


# ---------------------------------------------------------------- formulas
# Each returns the 0-based varga sign for a sidereal longitude.


def d1(lon: float) -> int:
    """Rashi."""
    return _split(lon, 1)[0]


def d2_parashari(lon: float) -> int:
    """Hora (BPHS ch. 6): odd sign 0-15° Sun (Leo), 15-30° Moon (Cancer);
    even sign 0-15° Moon (Cancer), 15-30° Sun (Leo)."""
    s, _, part = _split(lon, 2)
    first_half = part == 0
    return LEO if first_half == _is_odd(s) else CANCER


def d2_parivritti(lon: float) -> int:
    """Parivritti (cyclic) hora: 24 horas counted continuously from Aries."""
    s, _, part = _split(lon, 2)
    return (2 * s + part) % 12


def d3_parashari(lon: float) -> int:
    """Drekkana (BPHS ch. 6): 0-10° same sign, 10-20° 5th from it, 20-30° 9th."""
    s, _, part = _split(lon, 3)
    return (s + 4 * part) % 12


def d3_parivritti(lon: float) -> int:
    """Parivritti drekkana: 36 drekkanas counted continuously from Aries."""
    s, _, part = _split(lon, 3)
    return (3 * s + part) % 12


def d4(lon: float) -> int:
    """Chaturthamsa (BPHS ch. 6): 7°30' parts ruled by 1st, 4th, 7th, 10th from the sign."""
    s, _, part = _split(lon, 4)
    return (s + 3 * part) % 12


def d7(lon: float) -> int:
    """Saptamsa (BPHS ch. 6): odd signs count from the sign, even from the 7th."""
    s, _, part = _split(lon, 7)
    start = s if _is_odd(s) else s + 6
    return (start + part) % 12


def d9(lon: float) -> int:
    """Navamsa (BPHS ch. 6): movable from the sign, fixed from the 9th, dual from the 5th
    (equivalently, the 108 navamsas run continuously from Aries)."""
    s, _, part = _split(lon, 9)
    start = (s, s + 8, s + 4)[_modality(s)]
    return (start + part) % 12


def d10(lon: float) -> int:
    """Dasamsa (BPHS ch. 6): odd signs from the sign, even signs from the 9th."""
    s, _, part = _split(lon, 10)
    start = s if _is_odd(s) else s + 8
    return (start + part) % 12


def d12(lon: float) -> int:
    """Dwadasamsa (BPHS ch. 6): 2°30' parts counted from the sign."""
    s, _, part = _split(lon, 12)
    return (s + part) % 12


def d16(lon: float) -> int:
    """Shodasamsa (BPHS ch. 6): movable from Aries, fixed from Leo, dual from Sagittarius."""
    s, _, part = _split(lon, 16)
    return ((ARIES, LEO, SAGITTARIUS)[_modality(s)] + part) % 12


def d20(lon: float) -> int:
    """Vimsamsa (BPHS ch. 6): movable from Aries, fixed from Sagittarius, dual from Leo."""
    s, _, part = _split(lon, 20)
    return ((ARIES, SAGITTARIUS, LEO)[_modality(s)] + part) % 12


def d24(lon: float) -> int:
    """Chaturvimsamsa / Siddhamsa (BPHS ch. 6): odd signs from Leo, even from Cancer."""
    s, _, part = _split(lon, 24)
    return ((LEO if _is_odd(s) else CANCER) + part) % 12


def d27(lon: float) -> int:
    """Saptavimsamsa / Bhamsa (BPHS ch. 6): fiery signs from Aries, earthy from Cancer,
    airy from Libra, watery from Capricorn."""
    s, _, part = _split(lon, 27)
    return ((ARIES, CANCER, LIBRA, CAPRICORN)[s % 4] + part) % 12


# Trimsamsa (BPHS ch. 6): unequal parts ruled by Mars, Saturn, Jupiter,
# Mercury, Venus (odd signs) and the reverse (even signs); each part maps to
# the ruler's odd sign (odd signs) or even sign (even signs).
_D30_ODD: Final = (
    (5.0, ARIES),
    (10.0, AQUARIUS),
    (18.0, SAGITTARIUS),
    (25.0, GEMINI),
    (30.0, LIBRA),
)
_D30_EVEN: Final = (
    (5.0, TAURUS),
    (12.0, VIRGO),
    (20.0, PISCES),
    (25.0, CAPRICORN),
    (30.0, SCORPIO),
)


def d30_parashari(lon: float) -> int:
    """Trimsamsa, Parashari unequal 5/5/8/7/5 degree parts."""
    s, d, _ = _split(lon, 1)
    for limit, sign in _D30_ODD if _is_odd(s) else _D30_EVEN:
        if d < limit:
            return sign
    return (_D30_ODD if _is_odd(s) else _D30_EVEN)[-1][1]


def d30_parivritti(lon: float) -> int:
    """Parivritti trimsamsa: 360 one-degree parts counted continuously from Aries."""
    s, _, part = _split(lon, 30)
    return (30 * s + part) % 12


def d40(lon: float) -> int:
    """Khavedamsa (BPHS ch. 6): odd signs from Aries, even from Libra."""
    s, _, part = _split(lon, 40)
    return ((ARIES if _is_odd(s) else LIBRA) + part) % 12


def d45(lon: float) -> int:
    """Akshavedamsa (BPHS ch. 6): movable from Aries, fixed from Leo, dual from Sagittarius."""
    s, _, part = _split(lon, 45)
    return ((ARIES, LEO, SAGITTARIUS)[_modality(s)] + part) % 12


def d60(lon: float) -> int:
    """Shashtiamsa (BPHS ch. 6): 30' parts counted from the sign itself."""
    s, _, part = _split(lon, 60)
    return (s + part) % 12


_Formula = Callable[[float], int]

_FIXED: Final[dict[int, _Formula]] = {
    1: d1,
    4: d4,
    7: d7,
    9: d9,
    10: d10,
    12: d12,
    16: d16,
    20: d20,
    24: d24,
    27: d27,
    40: d40,
    45: d45,
    60: d60,
}
_VARIANTS: Final[dict[int, dict[str, _Formula]]] = {
    2: {"parashari": d2_parashari, "parivritti": d2_parivritti},
    3: {"parashari": d3_parashari, "parivritti": d3_parivritti},
    30: {"parashari": d30_parashari, "parivritti": d30_parivritti},
}


def formula(division: int, methods: VargaMethods | None = None) -> tuple[_Formula, str]:
    """The sign formula and method name for a division."""
    if division in _FIXED:
        return _FIXED[division], "parashari"
    if division in _VARIANTS:
        method = getattr(methods or VargaMethods(), f"d{division}")
        return _VARIANTS[division][method], str(method)
    raise ValueError(f"unsupported division D{division}; supported: {DIVISIONS}")


def varga_sign(longitude: float, division: int, methods: VargaMethods | None = None) -> int:
    """Varga sign (1-12) of a sidereal longitude."""
    f, _ = formula(division, methods)
    return f(longitude) + 1


def vargottama(d1_longitude: float) -> bool:
    """Same sign in D1 and D9."""
    return sign_of(d1_longitude) == varga_sign(d1_longitude, 9)


def varga_chart(chart: Chart, division: int, methods: VargaMethods | None = None) -> VargaChart:
    """Divisional chart: each body's varga sign, with houses counted whole-sign
    from the varga Lagna."""
    f, method = formula(division, methods)
    lagna_sign = f(chart.lagna.longitude) + 1
    is_d9 = division == 9

    def house(sign: int) -> int:
        return (sign - lagna_sign) % 12 + 1

    planets = []
    for pp in chart.planets:
        sign = f(pp.longitude) + 1
        planets.append(
            VargaPlanet(
                planet=pp.planet,
                sign=sign,
                house=house(sign),
                sign_lord=SIGN_LORDS[sign],
                vargottama=(sign == pp.sign) if is_d9 else None,
            )
        )
    return VargaChart(
        division=division,
        method=method,
        lagna=VargaPlacement(sign=lagna_sign, house=1, sign_lord=SIGN_LORDS[lagna_sign]),
        lagna_vargottama=(lagna_sign == chart.lagna.sign) if is_d9 else None,
        planets=tuple(planets),
    )


def all_vargas(chart: Chart, methods: VargaMethods | None = None) -> tuple[VargaChart, ...]:
    """All 16 supported divisional charts, in DIVISIONS order."""
    return tuple(varga_chart(chart, n, methods) for n in DIVISIONS)


def vargottama_bodies(chart: Chart) -> tuple[str, ...]:
    """Keys of bodies ("lagna" or planet keys) that are vargottama."""
    out = ["lagna"] if vargottama(chart.lagna.longitude) else []
    out += [pp.planet.value for pp in chart.planets if vargottama(pp.longitude)]
    return tuple(out)


# ---------------------------------------------------------------- Vimshopaka (interface)


class VimshopakaScheme(StrEnum):
    """Varga groups for Vimshopaka bala (BPHS ch. 7)."""

    SHADVARGA = "shadvarga"
    SAPTAVARGA = "saptavarga"
    DASHAVARGA = "dashavarga"
    SHODASHAVARGA = "shodashavarga"


# Division -> weight; each scheme totals 20 (BPHS ch. 7).
VIMSHOPAKA_WEIGHTS: Final[dict[VimshopakaScheme, dict[int, float]]] = {
    VimshopakaScheme.SHADVARGA: {1: 6, 2: 2, 3: 4, 9: 5, 12: 2, 30: 1},
    VimshopakaScheme.SAPTAVARGA: {1: 5, 2: 2, 3: 3, 7: 2.5, 9: 4.5, 12: 2, 30: 1},
    VimshopakaScheme.DASHAVARGA: {
        1: 3, 2: 1.5, 3: 1.5, 7: 1.5, 9: 1.5, 10: 1.5, 12: 1.5, 16: 1.5, 30: 1.5, 60: 5,
    },
    VimshopakaScheme.SHODASHAVARGA: {
        1: 3.5, 2: 1, 3: 1, 4: 0.5, 7: 0.5, 9: 3, 10: 0.5, 12: 0.5,
        16: 2, 20: 0.5, 24: 0.5, 27: 0.5, 30: 1, 40: 0.5, 45: 0.5, 60: 4,
    },
}  # fmt: skip


def vimshopaka_bala(
    chart: Chart, scheme: VimshopakaScheme = VimshopakaScheme.SHODASHAVARGA
) -> dict[Planet, float]:
    """Vimshopaka bala (0-20 per planet). **Post-launch**: interface only."""
    raise NotImplementedError("Vimshopaka bala is scheduled post-launch (CLAUDE.md Step 3)")
