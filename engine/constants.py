"""Classical reference tables used by the D1 chart.

Identifiers here are stable machine keys, not user-facing text; display names
come from the i18n layer (CLAUDE.md Part 3, rule 6).

Sources (see docs/adr/0002-d1-chart-methods.md for the full discussion; chapter
numbers follow the R. Santhanam translation of BPHS and are to be confirmed
verse-by-verse by the project astrologer):

* Sign lordship, exaltation/debilitation, moolatrikona, natural, temporal and
  compound friendship: Brihat Parashara Hora Shastra (BPHS) ch. 3.
* Nakshatra lords: Vimshottari dasha order, BPHS ch. 46.
* Special aspects (Mars 4/8, Jupiter 5/9, Saturn 3/10): BPHS ch. 26.
* Combustion orbs: Surya Siddhanta ch. 9, as tabulated in B. V. Raman,
  *A Manual of Hindu Astrology*.
* Graha yuddha: Surya Siddhanta ch. 7.
"""

from typing import Final

from engine.models import Planet, Relationship

SIGN_KEYS: Final = (
    "aries",
    "taurus",
    "gemini",
    "cancer",
    "leo",
    "virgo",
    "libra",
    "scorpio",
    "sagittarius",
    "capricorn",
    "aquarius",
    "pisces",
)

NAKSHATRA_KEYS: Final = (
    "ashwini",
    "bharani",
    "krittika",
    "rohini",
    "mrigashira",
    "ardra",
    "punarvasu",
    "pushya",
    "ashlesha",
    "magha",
    "purva_phalguni",
    "uttara_phalguni",
    "hasta",
    "chitra",
    "swati",
    "vishakha",
    "anuradha",
    "jyeshtha",
    "mula",
    "purva_ashadha",
    "uttara_ashadha",
    "shravana",
    "dhanishta",
    "shatabhisha",
    "purva_bhadrapada",
    "uttara_bhadrapada",
    "revati",
)

NAKSHATRA_SPAN: Final = 360.0 / 27.0  # 13°20'
PADA_SPAN: Final = NAKSHATRA_SPAN / 4.0  # 3°20'

# The seven classical grahas plus the nodes, in traditional order.
GRAHAS: Final = (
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
SEVEN_PLANETS: Final = GRAHAS[:7]
OUTER_PLANETS: Final = (Planet.URANUS, Planet.NEPTUNE, Planet.PLUTO)

# Vimshottari order; nakshatra n (1-based) is ruled by NAKSHATRA_LORDS[(n-1) % 9].
NAKSHATRA_LORDS: Final = (
    Planet.KETU,
    Planet.VENUS,
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.RAHU,
    Planet.JUPITER,
    Planet.SATURN,
    Planet.MERCURY,
)

# Sign (1-12) -> lord.
SIGN_LORDS: Final[dict[int, Planet]] = {
    1: Planet.MARS,
    2: Planet.VENUS,
    3: Planet.MERCURY,
    4: Planet.MOON,
    5: Planet.SUN,
    6: Planet.MERCURY,
    7: Planet.VENUS,
    8: Planet.MARS,
    9: Planet.JUPITER,
    10: Planet.SATURN,
    11: Planet.SATURN,
    12: Planet.JUPITER,
}

# Exaltation sign and the degree range (within that sign) treated as exalted.
# BPHS splits Taurus for the Moon (0-3 exalted, 3-30 moolatrikona) and Virgo
# for Mercury (0-15 exalted, 15-20 moolatrikona, 20-30 own sign).
EXALTATION: Final[dict[Planet, tuple[int, float, float]]] = {
    Planet.SUN: (1, 0.0, 30.0),
    Planet.MOON: (2, 0.0, 3.0),
    Planet.MARS: (10, 0.0, 30.0),
    Planet.MERCURY: (6, 0.0, 15.0),
    Planet.JUPITER: (4, 0.0, 30.0),
    Planet.VENUS: (12, 0.0, 30.0),
    Planet.SATURN: (7, 0.0, 30.0),
}
# Deep exaltation degree (paramotcha) within the exaltation sign.
DEEP_EXALTATION_DEGREE: Final[dict[Planet, float]] = {
    Planet.SUN: 10.0,
    Planet.MOON: 3.0,
    Planet.MARS: 28.0,
    Planet.MERCURY: 15.0,
    Planet.JUPITER: 5.0,
    Planet.VENUS: 27.0,
    Planet.SATURN: 20.0,
}
DEBILITATION_SIGN: Final[dict[Planet, int]] = {
    p: (sign + 6 - 1) % 12 + 1 for p, (sign, _, _) in EXALTATION.items()
}

MOOLATRIKONA: Final[dict[Planet, tuple[int, float, float]]] = {
    Planet.SUN: (5, 0.0, 20.0),
    Planet.MOON: (2, 3.0, 30.0),
    Planet.MARS: (1, 0.0, 12.0),
    Planet.MERCURY: (6, 15.0, 20.0),
    Planet.JUPITER: (9, 0.0, 10.0),
    Planet.VENUS: (7, 0.0, 15.0),
    Planet.SATURN: (11, 0.0, 20.0),
}

# Rahu/Ketu exaltation schemes (texts disagree; selectable in ChartSettings).
NODE_EXALTATION: Final[dict[str, dict[Planet, int]]] = {
    "taurus": {Planet.RAHU: 2, Planet.KETU: 8},
    "gemini": {Planet.RAHU: 3, Planet.KETU: 9},
}

F, N, E = Relationship.FRIEND, Relationship.NEUTRAL, Relationship.ENEMY
# Natural (naisargika) friendship, BPHS ch. 3.
NATURAL_FRIENDSHIP: Final[dict[Planet, dict[Planet, Relationship]]] = {
    Planet.SUN: {
        Planet.MOON: F,
        Planet.MARS: F,
        Planet.JUPITER: F,
        Planet.MERCURY: N,
        Planet.VENUS: E,
        Planet.SATURN: E,
    },
    Planet.MOON: {
        Planet.SUN: F,
        Planet.MERCURY: F,
        Planet.MARS: N,
        Planet.JUPITER: N,
        Planet.VENUS: N,
        Planet.SATURN: N,
    },
    Planet.MARS: {
        Planet.SUN: F,
        Planet.MOON: F,
        Planet.JUPITER: F,
        Planet.VENUS: N,
        Planet.SATURN: N,
        Planet.MERCURY: E,
    },
    Planet.MERCURY: {
        Planet.SUN: F,
        Planet.VENUS: F,
        Planet.MARS: N,
        Planet.JUPITER: N,
        Planet.SATURN: N,
        Planet.MOON: E,
    },
    Planet.JUPITER: {
        Planet.SUN: F,
        Planet.MOON: F,
        Planet.MARS: F,
        Planet.SATURN: N,
        Planet.MERCURY: E,
        Planet.VENUS: E,
    },
    Planet.VENUS: {
        Planet.MERCURY: F,
        Planet.SATURN: F,
        Planet.MARS: N,
        Planet.JUPITER: N,
        Planet.SUN: E,
        Planet.MOON: E,
    },
    Planet.SATURN: {
        Planet.MERCURY: F,
        Planet.VENUS: F,
        Planet.JUPITER: N,
        Planet.SUN: E,
        Planet.MOON: E,
        Planet.MARS: E,
    },
}

# Temporal (tatkalika) friends: the other planet sits in the 2nd, 3rd, 4th,
# 10th, 11th or 12th sign counted from this planet.
TEMPORAL_FRIEND_DISTANCES: Final = frozenset({2, 3, 4, 10, 11, 12})

# Compound (panchadha) relationship = natural x temporal, BPHS ch. 3 v. 57-58.
COMPOUND: Final[dict[tuple[Relationship, bool], Relationship]] = {
    (F, True): Relationship.GREAT_FRIEND,
    (F, False): Relationship.NEUTRAL,
    (N, True): Relationship.FRIEND,
    (N, False): Relationship.ENEMY,
    (E, True): Relationship.NEUTRAL,
    (E, False): Relationship.GREAT_ENEMY,
}
del F, N, E

# Parashari sign aspects, counted inclusively from the planet's sign.
SPECIAL_ASPECTS: Final[dict[Planet, tuple[int, ...]]] = {
    Planet.MARS: (4, 7, 8),
    Planet.JUPITER: (5, 7, 9),
    Planet.SATURN: (3, 7, 10),
}
DEFAULT_ASPECTS: Final = (7,)

# Combustion orbs in degrees of longitude from the Sun: (direct, retrograde).
COMBUSTION_ORBS: Final[dict[Planet, tuple[float, float]]] = {
    Planet.MOON: (12.0, 12.0),
    Planet.MARS: (17.0, 17.0),
    Planet.MERCURY: (14.0, 12.0),
    Planet.JUPITER: (11.0, 11.0),
    Planet.VENUS: (10.0, 8.0),
    Planet.SATURN: (15.0, 15.0),
}

# Planets that can enter graha yuddha (the five tara grahas, Mars to Saturn).
WAR_PLANETS: Final = (Planet.MARS, Planet.MERCURY, Planet.JUPITER, Planet.VENUS, Planet.SATURN)
WAR_ORB: Final = 1.0

# ---------------------------------------------------------------- panchang names (i18n keys)

_TITHI_BASE: Final = (
    "pratipada",
    "dwitiya",
    "tritiya",
    "chaturthi",
    "panchami",
    "shashthi",
    "saptami",
    "ashtami",
    "navami",
    "dashami",
    "ekadashi",
    "dwadashi",
    "trayodashi",
    "chaturdashi",
)
# Tithi n (1-30) -> key. 1-14 Shukla, 15 Purnima, 16-29 Krishna, 30 Amavasya.
TITHI_KEYS: Final = (
    *(f"shukla_{n}" for n in _TITHI_BASE),
    "purnima",
    *(f"krishna_{n}" for n in _TITHI_BASE),
    "amavasya",
)

YOGA_KEYS: Final = (
    "vishkambha",
    "priti",
    "ayushman",
    "saubhagya",
    "shobhana",
    "atiganda",
    "sukarma",
    "dhriti",
    "shula",
    "ganda",
    "vriddhi",
    "dhruva",
    "vyaghata",
    "harshana",
    "vajra",
    "siddhi",
    "vyatipata",
    "variyana",
    "parigha",
    "shiva",
    "siddha",
    "sadhya",
    "shubha",
    "shukla",
    "brahma",
    "indra",
    "vaidhriti",
)

MOVABLE_KARANAS: Final = ("bava", "balava", "kaulava", "taitila", "garaja", "vanija", "vishti")


def karana_key(number: int) -> str:
    """Karana (1-60, half-tithis from Shukla Pratipada) -> key.

    1 = Kimstughna (fixed); 2-57 cycle through the 7 movable karanas;
    58 Shakuni, 59 Chatushpada, 60 Naga (fixed).
    """
    if number == 1:
        return "kimstughna"
    if number <= 57:
        return MOVABLE_KARANAS[(number - 2) % 7]
    return ("shakuni", "chatushpada", "naga")[number - 58]


# Lunar months, 1 = Chaitra. Amanta month number = (Sun's sidereal sign at the
# new moon that starts the month) % 12 + 1, i.e. Sun in Pisces -> Chaitra.
MASA_KEYS: Final = (
    "chaitra",
    "vaishakha",
    "jyeshtha",
    "ashadha",
    "shravana",
    "bhadrapada",
    "ashwin",
    "kartika",
    "margashirsha",
    "pausha",
    "magha",
    "phalguna",
)

# Vara 1 = Sunday ... 7 = Saturday.
VARA_LORDS: Final = (
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.MERCURY,
    Planet.JUPITER,
    Planet.VENUS,
    Planet.SATURN,
)
# Day divided into 8 parts from sunrise; part number (1-8) per vara.
RAHU_KAAL_PART: Final = {1: 8, 2: 2, 3: 7, 4: 5, 5: 6, 6: 4, 7: 3}
YAMAGANDA_PART: Final = {1: 5, 2: 4, 3: 3, 4: 2, 5: 1, 6: 7, 7: 6}
GULIKA_PART: Final = {1: 7, 2: 6, 3: 5, 4: 4, 5: 3, 6: 2, 7: 1}
