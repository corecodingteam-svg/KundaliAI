"""Ashtakavarga (BPHS, Ashtakavarga chapters): Bhinnashtakavarga (BAV) for the seven
planets and Sarvashtakavarga (SAV).

For each planet P, each of the eight contributors (Sun ... Saturn and the
Lagna) gives P a bindu in the houses listed below, counted inclusively from
the contributor's own sign. Row totals are fixed (Sun 48, Moon 49, Mars 39,
Mercury 54, Jupiter 56, Venus 52, Saturn 39), so SAV always totals 337.
Tables as tabulated in B. V. Raman, *Ashtakavarga System of Prediction*.
Reductions (trikona/ekadhipatya shodhana) and kakshya are post-launch.
"""

from __future__ import annotations

from typing import Final

from engine.chart import sign_distance
from engine.constants import SEVEN_PLANETS
from engine.models import Ashtakavarga, Chart, Planet

LAGNA: Final = "lagna"
Contributor = Planet | str

S, Mo, Ma, Me, J, V, Sa = SEVEN_PLANETS

BINDU_HOUSES: Final[dict[Planet, dict[Contributor, tuple[int, ...]]]] = {
    S: {
        S: (1, 2, 4, 7, 8, 9, 10, 11),
        Mo: (3, 6, 10, 11),
        Ma: (1, 2, 4, 7, 8, 9, 10, 11),
        Me: (3, 5, 6, 9, 10, 11, 12),
        J: (5, 6, 9, 11),
        V: (6, 7, 12),
        Sa: (1, 2, 4, 7, 8, 9, 10, 11),
        LAGNA: (3, 4, 6, 10, 11, 12),
    },
    Mo: {
        S: (3, 6, 7, 8, 10, 11),
        Mo: (1, 3, 6, 7, 10, 11),
        Ma: (2, 3, 5, 6, 9, 10, 11),
        Me: (1, 3, 4, 5, 7, 8, 10, 11),
        J: (1, 4, 7, 8, 10, 11, 12),
        V: (3, 4, 5, 7, 9, 10, 11),
        Sa: (3, 5, 6, 11),
        LAGNA: (3, 6, 10, 11),
    },
    Ma: {
        S: (3, 5, 6, 10, 11),
        Mo: (3, 6, 11),
        Ma: (1, 2, 4, 7, 8, 10, 11),
        Me: (3, 5, 6, 11),
        J: (6, 10, 11, 12),
        V: (6, 8, 11, 12),
        Sa: (1, 4, 7, 8, 9, 10, 11),
        LAGNA: (1, 3, 6, 10, 11),
    },
    Me: {
        S: (5, 6, 9, 11, 12),
        Mo: (2, 4, 6, 8, 10, 11),
        Ma: (1, 2, 4, 7, 8, 9, 10, 11),
        Me: (1, 3, 5, 6, 9, 10, 11, 12),
        J: (6, 8, 11, 12),
        V: (1, 2, 3, 4, 5, 8, 9, 11),
        Sa: (1, 2, 4, 7, 8, 9, 10, 11),
        LAGNA: (1, 2, 4, 6, 8, 10, 11),
    },
    J: {
        S: (1, 2, 3, 4, 7, 8, 9, 10, 11),
        Mo: (2, 5, 7, 9, 11),
        Ma: (1, 2, 4, 7, 8, 10, 11),
        Me: (1, 2, 4, 5, 6, 9, 10, 11),
        J: (1, 2, 3, 4, 7, 8, 10, 11),
        V: (2, 5, 6, 9, 10, 11),
        Sa: (3, 5, 6, 12),
        LAGNA: (1, 2, 4, 5, 6, 7, 9, 10, 11),
    },
    V: {
        S: (8, 11, 12),
        Mo: (1, 2, 3, 4, 5, 8, 9, 11, 12),
        Ma: (3, 5, 6, 9, 11, 12),
        Me: (3, 5, 6, 9, 11),
        J: (5, 8, 9, 10, 11),
        V: (1, 2, 3, 4, 5, 8, 9, 10, 11),
        Sa: (3, 4, 5, 8, 9, 10, 11),
        LAGNA: (1, 2, 3, 4, 5, 8, 9, 11),
    },
    Sa: {
        S: (1, 2, 4, 7, 8, 10, 11),
        Mo: (3, 6, 11),
        Ma: (3, 5, 6, 10, 11, 12),
        Me: (6, 8, 9, 10, 11, 12),
        J: (5, 6, 11, 12),
        V: (6, 11, 12),
        Sa: (3, 5, 6, 11),
        LAGNA: (1, 3, 4, 6, 10, 11),
    },
}
ROW_TOTALS: Final = {S: 48, Mo: 49, Ma: 39, Me: 54, J: 56, V: 52, Sa: 39}
SAV_TOTAL: Final = 337


def _signs(chart: Chart) -> dict[Contributor, int]:
    out: dict[Contributor, int] = {p: chart.planet(p).sign for p in SEVEN_PLANETS}
    out[LAGNA] = chart.lagna.sign
    return out


def bhinnashtakavarga(chart: Chart, planet: Planet) -> tuple[int, ...]:
    """Bindus (0-8) of ``planet`` in each sign, Aries first."""
    signs = _signs(chart)
    bav = [0] * 12
    for contributor, houses in BINDU_HOUSES[planet].items():
        for sign in range(1, 13):
            if sign_distance(signs[contributor], sign) in houses:
                bav[sign - 1] += 1
    return tuple(bav)


def ashtakavarga(chart: Chart) -> Ashtakavarga:
    """BAV for the seven planets and SAV."""
    bav = {p: bhinnashtakavarga(chart, p) for p in SEVEN_PLANETS}
    sav = tuple(sum(row[i] for row in bav.values()) for i in range(12))
    return Ashtakavarga(bhinnashtakavarga=bav, sarvashtakavarga=sav, total=sum(sav))


def transit_bindus(chart: Chart, planet: Planet, sign: int) -> int:
    """Bindus in ``planet``'s BAV for the sign it transits (0-8; 4+ is
    generally favourable). Rahu/Ketu have no BAV and raise ValueError."""
    if planet not in BINDU_HOUSES:
        raise ValueError(f"{planet} has no Bhinnashtakavarga")
    if not 1 <= sign <= 12:
        raise ValueError("sign must be 1-12")
    return bhinnashtakavarga(chart, planet)[sign - 1]
