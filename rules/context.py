"""Evaluation context: facts derived from engine outputs for rule predicates.

Houses are whole-sign houses counted from a reference (Lagna, Moon or a
planet), as in Parashari rule texts, regardless of the chart's display house
system. Nothing here touches the database; everything comes from the engine.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property

from engine.chart import angular_distance, sign_distance
from engine.constants import SIGN_LORDS, SPECIAL_ASPECTS
from engine.matching import manglik
from engine.models import (
    Ashtakavarga,
    Chart,
    Dignity,
    ManglikResult,
    MatchingSettings,
    Planet,
    VargaChart,
)
from engine.strength.ashtakavarga import ashtakavarga
from engine.vargas import varga_chart
from rules.models import RuleSettings

GRAHAS = (
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.MERCURY,
    Planet.JUPITER,
    Planet.VENUS,
    Planet.SATURN,
    Planet.RAHU,
    Planet.KETU,
)
NATURAL_BENEFICS = frozenset({Planet.JUPITER, Planet.VENUS, Planet.MERCURY})
NATURAL_MALEFICS = frozenset({Planet.SUN, Planet.MARS, Planet.SATURN, Planet.RAHU, Planet.KETU})

HOUSE_TYPES: dict[str, frozenset[int]] = {
    "kendra": frozenset({1, 4, 7, 10}),
    "trikona": frozenset({1, 5, 9}),
    "dusthana": frozenset({6, 8, 12}),
    "upachaya": frozenset({3, 6, 10, 11}),
}

SIGN_NAMES = (
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
)  # fmt: skip


def planet_name(p: Planet) -> str:
    """English name for explanations (internal/review text, not app UI)."""
    return p.value.capitalize()


@dataclass
class Context:
    """Facts about one chart, computed lazily and cached."""

    chart: Chart
    settings: RuleSettings = field(default_factory=RuleSettings)

    # -- basic positions ------------------------------------------------------------

    @cached_property
    def sign(self) -> dict[Planet, int]:
        return {pp.planet: pp.sign for pp in self.chart.planets}

    @cached_property
    def longitude(self) -> dict[Planet, float]:
        return {pp.planet: pp.longitude for pp in self.chart.planets}

    @cached_property
    def lagna_sign(self) -> int:
        return self.chart.lagna.sign

    def ref_sign(self, ref: str) -> int:
        """Sign of a reference point: 'lagna', 'moon' or a planet key."""
        if ref == "lagna":
            return self.lagna_sign
        return self.sign[self.resolve(ref)]

    def resolve(self, token: str) -> Planet:
        """Planet key or 'lord_of_<n>' (lord of the n-th house from Lagna)."""
        if token.startswith("lord_of_"):
            return self.house_lord(int(token.removeprefix("lord_of_")))
        return Planet(token)

    def house_sign(self, house: int, ref: str = "lagna") -> int:
        """Sign of the n-th house counted from a reference."""
        return (self.ref_sign(ref) + house - 2) % 12 + 1

    def house_of(self, planet: Planet, ref: str = "lagna") -> int:
        """Whole-sign house of a planet counted from a reference."""
        return sign_distance(self.ref_sign(ref), self.sign[planet])

    def house_lord(self, house: int, ref: str = "lagna") -> Planet:
        return SIGN_LORDS[self.house_sign(house, ref)]

    def occupants(self, house: int, ref: str = "lagna") -> list[Planet]:
        target = self.house_sign(house, ref)
        return [p for p in GRAHAS if self.sign[p] == target]

    # -- qualities ------------------------------------------------------------------

    def dignity(self, planet: Planet) -> Dignity | None:
        return self.chart.planet(planet).dignity

    def combust(self, planet: Planet) -> bool:
        return self.chart.planet(planet).combust

    def retrograde(self, planet: Planet) -> bool:
        return self.chart.planet(planet).retrograde

    @cached_property
    def moon_waxing(self) -> bool:
        return (self.longitude[Planet.MOON] - self.longitude[Planet.SUN]) % 360.0 < 180.0

    @cached_property
    def moon_benefic(self) -> bool:
        """Waxing (BPHS default) or, with the 'ashtami' setting, from Shukla
        Ashtami (elongation 84°) to Krishna Ashtami (elongation 276°)."""
        elong = (self.longitude[Planet.MOON] - self.longitude[Planet.SUN]) % 360.0
        if self.settings.moon_benefic == "ashtami":
            return 84.0 <= elong < 276.0
        return elong < 180.0

    @cached_property
    def mercury_benefic(self) -> bool:
        """Mercury is benefic alone or with benefics, malefic with any malefic
        in the same sign (owner decision, ADR 0005)."""
        s = self.sign[Planet.MERCURY]
        others = [p for p in GRAHAS if p is not Planet.MERCURY and self.sign[p] == s]
        return not any(self._static_malefic(p) for p in others)

    def _static_malefic(self, planet: Planet) -> bool:
        if planet is Planet.MOON:
            return not self.moon_benefic
        return planet in NATURAL_MALEFICS

    def is_benefic(self, planet: Planet) -> bool:
        """Jupiter and Venus always; Mercury by association; Moon per setting."""
        if planet is Planet.MOON:
            return self.moon_benefic
        if planet is Planet.MERCURY:
            return self.mercury_benefic
        return planet in NATURAL_BENEFICS

    def is_malefic(self, planet: Planet) -> bool:
        return not self.is_benefic(planet)

    def aspected_signs(self, planet: Planet) -> frozenset[int]:
        """Parashari sign aspects (7th for all; Mars 4/8, Jupiter 5/9, Saturn
        3/10; Rahu/Ketu per chart settings)."""
        if planet in (Planet.RAHU, Planet.KETU):
            dists: tuple[int, ...] = tuple(self.chart.settings.node_aspects)
        else:
            dists = SPECIAL_ASPECTS.get(planet, (7,))
        s = self.sign[planet]
        return frozenset((s + d - 2) % 12 + 1 for d in dists)

    def separation(self, a: Planet, b: Planet) -> float:
        return angular_distance(self.longitude[a], self.longitude[b])

    # -- derived engine outputs -------------------------------------------------------

    @cached_property
    def _vargas(self) -> dict[int, VargaChart]:
        return {}

    def varga(self, division: int) -> VargaChart:
        if division not in self._vargas:
            self._vargas[division] = varga_chart(self.chart, division)
        return self._vargas[division]

    @cached_property
    def ashtakavarga(self) -> Ashtakavarga:
        return ashtakavarga(self.chart)

    @cached_property
    def manglik(self) -> ManglikResult:
        return manglik(self.chart, MatchingSettings())
