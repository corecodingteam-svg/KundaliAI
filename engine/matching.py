"""Ashtakoota Guna Milan (36 points) and Manglik (Kuja) dosha.

Inputs are the bride's and groom's D1 charts (the classical tables are
role-specific for Varna, Vashya, Tara and Gana). Every koota returns its raw
score, its score after any dosha cancellation, the displayed ``points``, an
i18n ``explanation_key`` and ``params`` (keys, never text).

Tables that vary between published sources (Vashya, Yoni, Gana) live in the
versioned data file ``engine/tables/matching_v1.yaml``; every result reports
``tables_version``. Varna, Tara, Graha Maitri, Bhakoot and Nadi are classical
and fixed here. Choices: docs/adr/0004-panchang-transits-matching.md.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

import yaml

from engine.chart import sign_distance
from engine.constants import NATURAL_FRIENDSHIP, SIGN_LORDS, SPECIAL_ASPECTS
from engine.models import (
    Chart,
    KootaResult,
    ManglikResult,
    MatchingResult,
    MatchingSettings,
    Planet,
    Relationship,
)

TABLES_FILE: Final = Path(__file__).resolve().parent / "tables" / "matching_v1.yaml"


def _load_tables(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data


_T: Final = _load_tables(TABLES_FILE)
TABLES_VERSION: Final[str] = str(_T["version"])

# ---------------------------------------------------------------- classical tables (code)

# Varna by Moon sign (1-12): 4 Brahmin, 3 Kshatriya, 2 Vaishya, 1 Shudra.
VARNA: Final = {4: 4, 8: 4, 12: 4, 1: 3, 5: 3, 9: 3, 2: 2, 6: 2, 10: 2, 3: 1, 7: 1, 11: 1}
VARNA_KEYS: Final = {4: "brahmin", 3: "kshatriya", 2: "vaishya", 1: "shudra"}

# Tara: count inclusive from one nakshatra to the other, mod 9.
BAD_TARAS: Final = frozenset({3, 5, 7})  # Vipat, Pratyak, Naidhana

F, N, E = Relationship.FRIEND, Relationship.NEUTRAL, Relationship.ENEMY
MAITRI_POINTS: Final = {
    frozenset({F}): 5.0,
    frozenset({F, N}): 4.0,
    frozenset({N}): 3.0,
    frozenset({F, E}): 1.0,
    frozenset({N, E}): 0.5,
    frozenset({E}): 0.0,
}

# Bhakoot: inclusive sign distances (from bride to groom) that are doshas.
BHAKOOT_DOSHA: Final = frozenset({2, 12, 5, 9, 6, 8})

# Nadi per nakshatra: zig-zag adi, madhya, antya, antya, madhya, adi.
_NADI_CYCLE: Final = ("adi", "madhya", "antya", "antya", "madhya", "adi")

# House (from Lagna) -> Mars signs that cancel Manglik there (commonly cited:
# 2nd Gemini/Virgo, 4th Aries/Scorpio, 7th Cancer/Capricorn, 8th
# Sagittarius/Pisces, 12th Taurus/Libra).
MANGLIK_HOUSE_SIGNS: Final = {2: (3, 6), 4: (1, 8), 7: (4, 10), 8: (9, 12), 12: (2, 7)}

# ---------------------------------------------------------------- data-file tables

_VASHYA_GROUPS: Final[dict[int, str | list[str]]] = {
    int(k): v for k, v in _T["vashya"]["groups"].items()
}
_VASHYA_POINTS: Final[dict[frozenset[str], float]] = {
    frozenset(pair.split("-")): float(v) for pair, v in _T["vashya"]["points"].items()
}
YONI_ANIMALS: Final[tuple[str, ...]] = tuple(_T["yoni"]["animals"])
NAKSHATRA_YONI: Final[tuple[tuple[str, str], ...]] = tuple(
    (a, g) for a, g in _T["yoni"]["nakshatras"]
)
YONI_MATRIX: Final[tuple[tuple[int, ...], ...]] = tuple(tuple(r) for r in _T["yoni"]["matrix"])
NAKSHATRA_GANA: Final[tuple[str, ...]] = tuple(_T["gana"]["nakshatras"])
GANA_POINTS: Final[dict[tuple[str, str], float]] = {
    (k.split("-")[0], k.split("-")[1]): float(v) for k, v in _T["gana"]["points"].items()
}


def nadi(nakshatra: int) -> str:
    """Nadi of a nakshatra (1-27)."""
    return _NADI_CYCLE[(nakshatra - 1) % 6]


def vashya(sign: int, degree_in_sign: float) -> str:
    """Vashya group; split signs change group at 15°."""
    g = _VASHYA_GROUPS[sign]
    if isinstance(g, list):
        return g[0] if degree_in_sign < 15 else g[1]
    return g


def tara(from_nak: int, to_nak: int) -> int:
    """Tara number 1-9 counted inclusively from one nakshatra to another."""
    return (to_nak - from_nak) % 27 % 9 + 1


# ---------------------------------------------------------------- kootas


class _Moon:
    def __init__(self, chart: Chart) -> None:
        m = chart.planet(Planet.MOON)
        self.sign, self.deg, self.nak, self.pada = m.sign, m.degree_in_sign, m.nakshatra, m.pada
        self.lord = SIGN_LORDS[m.sign]


def _koota(koota: str, points: float, max_points: float, key: str, **params: str) -> KootaResult:
    return KootaResult(
        koota=koota,
        points=points,
        raw_score=points,
        score_after_cancellation=points,
        max_points=max_points,
        explanation_key=f"matching.{koota}.{key}",
        params=params,
    )


def _dosha(
    koota: str, max_points: float, reasons: list[str], s: MatchingSettings, params: dict[str, str]
) -> KootaResult:
    cancelled = bool(reasons)
    after = max_points if cancelled else 0.0
    return KootaResult(
        koota=koota,
        points=after if s.display_score == "after_cancellation" else 0.0,
        raw_score=0.0,
        score_after_cancellation=after,
        max_points=max_points,
        explanation_key=f"matching.{koota}.{'dosha_cancelled' if cancelled else 'dosha'}",
        params=params,
        dosha=True,
        cancelled=cancelled,
        cancellation_keys=tuple(f"matching.cancel.{r}" for r in reasons),
    )


def _varna(b: _Moon, g: _Moon) -> KootaResult:
    vb, vg = VARNA[b.sign], VARNA[g.sign]
    ok = vg >= vb
    return _koota(
        "varna", 1.0 if ok else 0.0, 1, "compatible" if ok else "groom_lower",
        bride=VARNA_KEYS[vb], groom=VARNA_KEYS[vg],
    )  # fmt: skip


def _vashya(b: _Moon, g: _Moon) -> KootaResult:
    vb, vg = vashya(b.sign, b.deg), vashya(g.sign, g.deg)
    pts = _VASHYA_POINTS[frozenset({vb, vg})]
    key = "same" if vb == vg else ("compatible" if pts >= 1 else "incompatible")
    return _koota("vashya", pts, 2, key, bride=vb, groom=vg)


def _tara(b: _Moon, g: _Moon) -> KootaResult:
    t1, t2 = tara(b.nak, g.nak), tara(g.nak, b.nak)
    good = (t1 not in BAD_TARAS) + (t2 not in BAD_TARAS)
    key = ("both_inauspicious", "one_auspicious", "both_auspicious")[good]
    return _koota("tara", 1.5 * good, 3, key, bride_to_groom=str(t1), groom_to_bride=str(t2))


def _yoni(b: _Moon, g: _Moon) -> KootaResult:
    yb, yg = NAKSHATRA_YONI[b.nak - 1][0], NAKSHATRA_YONI[g.nak - 1][0]
    pts = float(YONI_MATRIX[YONI_ANIMALS.index(yb)][YONI_ANIMALS.index(yg)])
    key = {4: "same", 3: "friendly", 2: "neutral", 1: "enemy", 0: "sworn_enemy"}[int(pts)]
    return _koota("yoni", pts, 4, key, bride=yb, groom=yg)


def _relation(a: Planet, b: Planet) -> Relationship:
    return Relationship.FRIEND if a == b else NATURAL_FRIENDSHIP[a][b]


def _maitri(b: _Moon, g: _Moon) -> KootaResult:
    if b.lord == g.lord:
        return _koota("graha_maitri", 5, 5, "same_lord", bride=b.lord.value, groom=g.lord.value)
    pts = MAITRI_POINTS[frozenset({_relation(b.lord, g.lord), _relation(g.lord, b.lord)})]
    key = {5.0: "friends", 4.0: "friend_neutral", 3.0: "neutral", 1.0: "friend_enemy",
           0.5: "neutral_enemy", 0.0: "enemies"}[pts]  # fmt: skip
    return _koota("graha_maitri", pts, 5, key, bride=b.lord.value, groom=g.lord.value)


def _gana(b: _Moon, g: _Moon) -> KootaResult:
    gb, gg = NAKSHATRA_GANA[b.nak - 1], NAKSHATRA_GANA[g.nak - 1]
    pts = GANA_POINTS[(gb, gg)]
    key = "same" if gb == gg else ("compatible" if pts >= 5 else "incompatible")
    return _koota("gana", pts, 6, key, bride=gb, groom=gg)


def _bhakoot(b: _Moon, g: _Moon, s: MatchingSettings) -> KootaResult:
    d1, d2 = sign_distance(b.sign, g.sign), sign_distance(g.sign, b.sign)
    pair = f"{min(d1, d2)}_{max(d1, d2)}"
    if d1 not in BHAKOOT_DOSHA:
        return _koota("bhakoot", 7, 7, "auspicious", distance=pair)
    reasons = []
    if "same_sign_lord" in s.bhakoot_cancellations and b.lord == g.lord:
        reasons.append("same_sign_lord")
    if (
        "friendly_sign_lords" in s.bhakoot_cancellations
        and b.lord != g.lord
        and _relation(b.lord, g.lord) == F
        and _relation(g.lord, b.lord) == F
    ):
        reasons.append("friendly_sign_lords")
    return _dosha("bhakoot", 7, reasons, s, {"distance": pair})


def _nadi(b: _Moon, g: _Moon, s: MatchingSettings) -> KootaResult:
    nb, ng = nadi(b.nak), nadi(g.nak)
    if nb != ng:
        return _koota("nadi", 8, 8, "different", bride=nb, groom=ng)
    rules = s.nadi_cancellations
    reasons = []
    if "same_nakshatra_different_sign" in rules and b.nak == g.nak and b.sign != g.sign:
        reasons.append("same_nakshatra_different_sign")
    if "same_sign_different_nakshatra" in rules and b.sign == g.sign and b.nak != g.nak:
        reasons.append("same_sign_different_nakshatra")
    if "different_pada" in rules and b.nak == g.nak and b.pada != g.pada:
        reasons.append("different_pada")
    return _dosha("nadi", 8, reasons, s, {"bride": nb, "groom": ng})


# ---------------------------------------------------------------- manglik


def manglik(chart: Chart, settings: MatchingSettings | None = None) -> ManglikResult:
    """Mars in a Manglik house counted (whole sign) from Lagna, Moon and/or
    Venus, with the enabled cancellation rules applied.

    Severity (before cancellations): none, mild (one reference) or strong
    (two or three). ``status_key`` is a calm wording key for the app.
    """
    s = settings or MatchingSettings()
    mars = chart.planet(Planet.MARS)
    refs = {
        "lagna": chart.lagna.sign,
        "moon": chart.planet(Planet.MOON).sign,
        "venus": chart.planet(Planet.VENUS).sign,
    }
    houses = {r: sign_distance(refs[r], mars.sign) for r in s.manglik_references}
    flagged = tuple(r for r, h in houses.items() if h in s.manglik_houses)

    rules = s.manglik_cancellations
    reasons: list[str] = []
    if "own_or_exalted_sign" in rules and mars.sign in (1, 8, 10):
        reasons.append("own_or_exalted_sign")
    if "leo_or_aquarius" in rules and mars.sign in (5, 11):
        reasons.append("leo_or_aquarius")
    if "house_specific_sign" in rules:
        lagna_house = sign_distance(refs["lagna"], mars.sign)
        if mars.sign in MANGLIK_HOUSE_SIGNS.get(lagna_house, ()):
            reasons.append("house_specific_sign")
    if "jupiter_conjunct_or_aspect" in rules:
        jup = chart.planet(Planet.JUPITER).sign
        aspects = {(jup + d - 2) % 12 + 1 for d in SPECIAL_ASPECTS[Planet.JUPITER]}
        if mars.sign == jup or mars.sign in aspects:
            reasons.append("jupiter_conjunct_or_aspect")

    present = bool(flagged)
    cancelled = present and bool(reasons)
    severity = "none" if not present else ("mild" if len(flagged) == 1 else "strong")
    status = "not_present" if not present else ("balanced" if cancelled else severity)
    return ManglikResult(
        manglik=present and not cancelled,
        present=present,
        severity=severity,
        status_key=f"manglik.status.{status}",
        from_references=flagged,
        mars_houses=houses,
        cancelled=cancelled,
        cancellation_keys=tuple(f"manglik.cancel.{r}" for r in reasons) if present else (),
    )


def verdict_key(total: float) -> str:
    """Conventional bands: <18 not recommended, 18-24 average, 25-32 good, 33+ excellent."""
    if total < 18:
        return "matching.verdict.not_recommended"
    if total < 25:
        return "matching.verdict.average"
    if total < 33:
        return "matching.verdict.good"
    return "matching.verdict.excellent"


def match(bride: Chart, groom: Chart, settings: MatchingSettings | None = None) -> MatchingResult:
    """Ashtakoota Guna Milan between two D1 charts, plus Manglik for each.

    An uncancelled Nadi or Bhakoot dosha is always flagged in ``flags``,
    whatever the total.
    """
    s = settings or MatchingSettings()
    b, g = _Moon(bride), _Moon(groom)
    kootas = (
        _varna(b, g),
        _vashya(b, g),
        _tara(b, g),
        _yoni(b, g),
        _maitri(b, g),
        _gana(b, g),
        _bhakoot(b, g, s),
        _nadi(b, g, s),
    )
    total = sum(k.points for k in kootas)
    bm, gm = manglik(bride, s), manglik(groom, s)
    flags = tuple(f"matching.flag.{k.koota}_dosha" for k in kootas if k.dosha and not k.cancelled)
    return MatchingResult(
        settings=s,
        tables_version=TABLES_VERSION,
        total=total,
        total_raw=sum(k.raw_score for k in kootas),
        total_after_cancellation=sum(k.score_after_cancellation for k in kootas),
        kootas=kootas,
        bride_manglik=bm,
        groom_manglik=gm,
        manglik_cancelled_by_both=s.cancel_manglik_if_both and bm.manglik and gm.manglik,
        verdict_key=verdict_key(total),
        flags=flags,
    )
