"""Rule condition language: parsing, validation and evaluation.

A condition is a YAML mapping with exactly one key, either a combinator
(``all``, ``any``, ``none`` with a list of conditions) or a predicate with an
argument mapping, e.g.::

    condition:
      all:
        - planet_in_house: {planet: jupiter, house: [1, 4, 7, 10], from: moon}
        - not_combust: {planet: jupiter}

Planet arguments accept a planet key (``sun`` … ``ketu``) or ``lord_of_<n>``
(the lord of the n-th house from the Lagna). ``from`` accepts ``lagna``,
``moon`` or any planet token. Houses are whole-sign houses counted from
``from`` (default Lagna).

Every predicate validates its arguments at load time (unknown keys, bad
values) and raises :class:`RuleError` naming the file, rule id and field.
Evaluation returns a :class:`Match` with the planets involved and reasons
as translatable messages (:class:`rules.models.Msg`, keys ``reason.*``;
texts in ``content/i18n/<lang>/rules.yaml``).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, ClassVar

import yaml
from pydantic import ValidationError

from engine.constants import EXALTATION, SIGN_LORDS
from engine.models import Dignity, Planet
from rules.context import GRAHAS, HOUSE_TYPES, Context
from rules.models import Msg, MsgArg, Remedy, Rule

LIBRARY_DIR = Path(__file__).resolve().parent / "library"
SEVEN = (
    Planet.SUN,
    Planet.MOON,
    Planet.MARS,
    Planet.MERCURY,
    Planet.JUPITER,
    Planet.VENUS,
    Planet.SATURN,
)


class RuleError(ValueError):
    """A rule file problem, with file, rule id and field path in the message."""


def M(key: str, **args: MsgArg) -> Msg:  # noqa: N802 (short message constructor)
    """Reason message ``reason.<key>`` (text lives in content/i18n/*/rules.yaml)."""
    return Msg(key=f"reason.{key}", args=args)


def _hs(houses: frozenset[int]) -> list[int]:
    return sorted(houses)


# ---------------------------------------------------------------- results


@dataclass(frozen=True)
class Match:
    """Result of evaluating a condition."""

    ok: bool
    planets: frozenset[Planet] = frozenset()
    reasons: tuple[Msg, ...] = ()

    @staticmethod
    def no() -> Match:
        return Match(False)


# ---------------------------------------------------------------- argument parsing


class _Args:
    """Typed access to a predicate's argument mapping with path-aware errors."""

    def __init__(self, raw: Any, path: str, allowed: Iterable[str]) -> None:
        if not isinstance(raw, dict):
            raise RuleError(f"{path}: arguments must be a mapping")
        unknown = set(raw) - set(allowed)
        if unknown:
            raise RuleError(
                f"{path}: unknown argument(s) {sorted(unknown)}; allowed {sorted(allowed)}"
            )
        self.raw, self.path = raw, path

    def _need(self, key: str) -> Any:
        if key not in self.raw:
            raise RuleError(f"{self.path}.{key}: required")
        return self.raw[key]

    def planet(
        self, key: str = "planet", *, required: bool = True, allow_lagna: bool = False
    ) -> str | None:
        if key not in self.raw and not required:
            return None
        v = self._need(key)
        return _token(v, f"{self.path}.{key}", allow_lagna=allow_lagna)

    def planets(self, key: str, minimum: int = 1) -> tuple[str, ...]:
        v = self._need(key)
        if not isinstance(v, list) or len(v) < minimum:
            raise RuleError(f"{self.path}.{key}: must be a list of at least {minimum} planets")
        return tuple(_token(x, f"{self.path}.{key}[{i}]") for i, x in enumerate(v))

    def ref(self, key: str = "from") -> str:
        v = self.raw.get(key, "lagna")
        return _token(v, f"{self.path}.{key}", allow_lagna=True)

    def ints(self, key: str, lo: int, hi: int, *, required: bool = True) -> frozenset[int]:
        if key not in self.raw and not required:
            return frozenset()
        v = self._need(key)
        items = v if isinstance(v, list) else [v]
        if not items or not all(isinstance(x, int) and lo <= x <= hi for x in items):
            raise RuleError(f"{self.path}.{key}: must be an integer {lo}-{hi} or a list of them")
        return frozenset(items)

    def int(self, key: str, lo: int, hi: int) -> int:
        v = self._need(key)
        if not isinstance(v, int) or not lo <= v <= hi:
            raise RuleError(f"{self.path}.{key}: must be an integer {lo}-{hi}")
        return v

    def choice(self, key: str, options: Iterable[str], default: str | None = None) -> str:
        v = self.raw.get(key, default)
        opts = list(options)
        if v not in opts:
            raise RuleError(f"{self.path}.{key}: must be one of {opts}, got {v!r}")
        return str(v)

    def choices(self, key: str, options: Iterable[str]) -> frozenset[str]:
        v = self._need(key)
        items = v if isinstance(v, list) else [v]
        opts = set(options)
        bad = [x for x in items if x not in opts]
        if bad or not items:
            raise RuleError(f"{self.path}.{key}: invalid {bad or 'empty'}; allowed {sorted(opts)}")
        return frozenset(items)

    def boolean(self, key: str, default: bool) -> bool:
        v = self.raw.get(key, default)
        if not isinstance(v, bool):
            raise RuleError(f"{self.path}.{key}: must be true or false")
        return v


_PLANET_KEYS = {p.value for p in GRAHAS}


def _token(v: Any, path: str, *, allow_lagna: bool = False) -> str:
    if isinstance(v, str):
        if v in _PLANET_KEYS or (allow_lagna and v == "lagna"):
            return v
        if v.startswith("lord_of_") and v.removeprefix("lord_of_").isdigit():
            n = int(v.removeprefix("lord_of_"))
            if 1 <= n <= 12:
                return v
    extra = ", 'lagna'" if allow_lagna else ""
    raise RuleError(f"{path}: expected a planet key, 'lord_of_<1-12>'{extra}; got {v!r}")


# ---------------------------------------------------------------- nodes


class Node:
    """A parsed condition."""

    name: ClassVar[str] = ""

    def evaluate(self, ctx: Context) -> Match:
        raise NotImplementedError

    def describe(self) -> Msg:
        """Static description (used for negations and cancellations)."""
        raise NotImplementedError

    def negated(self) -> Msg:
        """Statement that this condition does not hold."""
        return M("not", what=self.describe())


_PREDICATES: dict[str, Callable[[_Args], Node]] = {}
_ALLOWED: dict[str, tuple[str, ...]] = {}


def predicate(name: str, *allowed: str) -> Callable[[type[Node]], type[Node]]:
    """Register a predicate class under a YAML key with its allowed arguments."""

    def deco(cls: type[Node]) -> type[Node]:
        cls.name = name
        _PREDICATES[name] = cls.parse  # type: ignore[attr-defined]
        _ALLOWED[name] = allowed
        return cls

    return deco


@dataclass(frozen=True)
class _Combinator(Node):
    children: tuple[Node, ...]


class All(_Combinator):
    def evaluate(self, ctx: Context) -> Match:
        planets: frozenset[Planet] = frozenset()
        reasons: list[Msg] = []
        for c in self.children:
            m = c.evaluate(ctx)
            if not m.ok:
                return Match.no()
            planets |= m.planets
            reasons += m.reasons
        return Match(True, planets, tuple(reasons))

    def describe(self) -> Msg:
        return M("all_of", all=[c.describe() for c in self.children])


class AnyOf(_Combinator):
    def evaluate(self, ctx: Context) -> Match:
        hits = [m for m in (c.evaluate(ctx) for c in self.children) if m.ok]
        if not hits:
            return Match.no()
        planets = frozenset().union(*(m.planets for m in hits))
        return Match(True, planets, tuple(r for m in hits for r in m.reasons))

    def describe(self) -> Msg:
        return M("either", any=[c.describe() for c in self.children])


class NoneOf(_Combinator):
    def evaluate(self, ctx: Context) -> Match:
        if any(c.evaluate(ctx).ok for c in self.children):
            return Match.no()
        return Match(True, frozenset(), (M("list", items=[c.negated() for c in self.children]),))

    def describe(self) -> Msg:
        return M("none_of", items=[c.describe() for c in self.children])


# -- placement predicates -------------------------------------------------------------


@predicate("planet_in_house", "planet", "house", "from")
@dataclass(frozen=True)
class PlanetInHouse(Node):
    planet: str
    houses: frozenset[int]
    ref: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.planet() or "", a.ints("house", 1, 12), a.ref())

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        h = ctx.house_of(p, self.ref)
        if h not in self.houses:
            return Match.no()
        involved = {p} | ({ctx.resolve(self.ref)} if self.ref not in ("lagna",) else set())
        sign = ctx.sign[p]
        if self.planet.startswith("lord_of_"):
            msg = M(
                "lord_planet_in_house",
                planet=p.value,
                ref_lord=self.planet,
                house=h,
                ref=self.ref,
                sign=sign,
            )
        else:
            msg = M("planet_in_house", planet=p.value, house=h, ref=self.ref, sign=sign)
        return Match(True, frozenset(involved), (msg,))

    def describe(self) -> Msg:
        return M("d.planet_in_house", ref_planet=self.planet, houses=_hs(self.houses), ref=self.ref)


@predicate("planet_in_house_from", "planet", "house", "from")
@dataclass(frozen=True)
class PlanetInHouseFrom(PlanetInHouse):
    @classmethod
    def parse(cls, a: _Args) -> Node:
        if "from" not in a.raw:
            raise RuleError(f"{a.path}.from: required")
        return cls(a.planet() or "", a.ints("house", 1, 12), a.ref())


@predicate("planet_in_sign", "planet", "sign")
@dataclass(frozen=True)
class PlanetInSign(Node):
    planet: str
    signs: frozenset[int]

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.planet() or "", a.ints("sign", 1, 12))

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        if ctx.sign[p] not in self.signs:
            return Match.no()
        return Match(True, frozenset({p}), (M("planet_in_sign", planet=p.value, sign=ctx.sign[p]),))

    def describe(self) -> Msg:
        return M("d.planet_in_sign", ref_planet=self.planet, signs=sorted(self.signs))


@predicate("lord_of_house_in_house", "house", "in", "from")
@dataclass(frozen=True)
class LordInHouse(Node):
    house: int
    target: frozenset[int]
    ref: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.int("house", 1, 12), a.ints("in", 1, 12), a.ref())

    def evaluate(self, ctx: Context) -> Match:
        lord = ctx.house_lord(self.house, self.ref)
        h = ctx.house_of(lord, self.ref)
        if h not in self.target:
            return Match.no()
        msg = M(
            "lord_in_house",
            house=self.house,
            lord=self.house,
            planet=lord.value,
            house2=h,
            ref=self.ref,
        )
        return Match(True, frozenset({lord}), (msg,))

    def describe(self) -> Msg:
        return M("d.lord_in_house", house=self.house, lord=self.house, houses=_hs(self.target))


@predicate("lord_of_house_in_sign_type", "house", "type", "from")
@dataclass(frozen=True)
class LordInHouseType(Node):
    house: int
    kind: str
    ref: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.int("house", 1, 12), a.choice("type", HOUSE_TYPES), a.ref())

    def evaluate(self, ctx: Context) -> Match:
        lord = ctx.house_lord(self.house, self.ref)
        h = ctx.house_of(lord, self.ref)
        if h not in HOUSE_TYPES[self.kind]:
            return Match.no()
        msg = M(
            "lord_in_house_type",
            house=self.house,
            lord=self.house,
            planet=lord.value,
            htype=self.kind,
            house2=h,
        )
        return Match(True, frozenset({lord}), (msg,))

    def describe(self) -> Msg:
        return M("d.lord_in_house_type", house=self.house, lord=self.house, htype=self.kind)


@predicate("conjunct", "planets", "orb")
@dataclass(frozen=True)
class Conjunct(Node):
    planets: tuple[str, ...]
    orb: float | None

    @classmethod
    def parse(cls, a: _Args) -> Node:
        orb = a.raw.get("orb")
        if orb is not None and not (isinstance(orb, int | float) and 0 < orb <= 30):
            raise RuleError(f"{a.path}.orb: must be a number of degrees (0-30]")
        return cls(a.planets("planets", 2), float(orb) if orb is not None else None)

    def evaluate(self, ctx: Context) -> Match:
        ps = [ctx.resolve(t) for t in self.planets]
        if len(set(ps)) < len(ps) or len({ctx.sign[p] for p in ps}) != 1:
            return Match.no()
        if self.orb is not None and any(ctx.separation(ps[0], q) > self.orb for q in ps[1:]):
            return Match.no()
        msg = M("conjunct", planets=[p.value for p in ps], sign=ctx.sign[ps[0]])
        return Match(True, frozenset(ps), (msg,))

    def describe(self) -> Msg:
        return M("d.conjunct", refs=list(self.planets))


@predicate("aspects", "planet", "target", "from")
@dataclass(frozen=True)
class Aspects(Node):
    planet: str
    target: str | int
    ref: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        t = a.raw.get("target")
        target: str | int = (
            a.int("target", 1, 12) if isinstance(t, int) else _token(t, f"{a.path}.target")
        )
        return cls(a.planet() or "", target, a.ref())

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        if isinstance(self.target, int):
            sign = ctx.house_sign(self.target, self.ref)
            msg = M("aspects_house", planet=p.value, house=self.target, sign=sign)
            involved = {p}
        else:
            q = ctx.resolve(self.target)
            if q == p:
                return Match.no()
            sign = ctx.sign[q]
            msg = M("aspects_planet", planet=p.value, planet2=q.value, sign=sign)
            involved = {p, q}
        if sign not in ctx.aspected_signs(p):
            return Match.no()
        return Match(True, frozenset(involved), (msg,))

    def describe(self) -> Msg:
        if isinstance(self.target, int):
            return M("d.aspects_house", ref_planet=self.planet, house=self.target)
        return M("d.aspects_planet", ref_planet=self.planet, ref_target=self.target)


def _exchange(ctx: Context, p: Planet, q: Planet) -> bool:
    return p != q and SIGN_LORDS[ctx.sign[p]] == q and SIGN_LORDS[ctx.sign[q]] == p


@predicate("mutual_exchange", "lords_of", "planets")
@dataclass(frozen=True)
class MutualExchange(Node):
    tokens: tuple[str, str]

    @classmethod
    def parse(cls, a: _Args) -> Node:
        if ("lords_of" in a.raw) == ("planets" in a.raw):
            raise RuleError(f"{a.path}: give exactly one of lords_of or planets")
        if "lords_of" in a.raw:
            hs = a.raw["lords_of"]
            if not (
                isinstance(hs, list)
                and len(hs) == 2
                and all(isinstance(h, int) and 1 <= h <= 12 for h in hs)
            ):
                raise RuleError(f"{a.path}.lords_of: must be two house numbers")
            return cls((f"lord_of_{hs[0]}", f"lord_of_{hs[1]}"))
        ps = a.planets("planets", 2)
        if len(ps) != 2:
            raise RuleError(f"{a.path}.planets: must be exactly two planets")
        return cls((ps[0], ps[1]))

    def evaluate(self, ctx: Context) -> Match:
        p, q = ctx.resolve(self.tokens[0]), ctx.resolve(self.tokens[1])
        if not _exchange(ctx, p, q):
            return Match.no()
        return Match(
            True, frozenset({p, q}), (M("mutual_exchange", planet=p.value, planet2=q.value),)
        )

    def describe(self) -> Msg:
        return M("d.mutual_exchange", ref_a=self.tokens[0], ref_b=self.tokens[1])


RELATIONS = ("conjunct", "exchange", "aspect", "placement_aspect")


@predicate("lords_related", "lords_of", "relation", "same_planet")
@dataclass(frozen=True)
class LordsRelated(Node):
    houses: tuple[int, int]
    relations: frozenset[str]
    same_planet: bool

    @classmethod
    def parse(cls, a: _Args) -> Node:
        hs = a.raw.get("lords_of")
        if not (
            isinstance(hs, list)
            and len(hs) == 2
            and all(isinstance(h, int) and 1 <= h <= 12 for h in hs)
        ):
            raise RuleError(f"{a.path}.lords_of: must be two house numbers")
        rel = a.choices("relation", RELATIONS) if "relation" in a.raw else frozenset(RELATIONS)
        return cls((hs[0], hs[1]), rel, a.boolean("same_planet", True))

    def _relation(self, ctx: Context, p: Planet, q: Planet, h1: int, h2: int) -> Msg | None:
        """Reason for the first sambandha found, else None."""

        def pair(key: str, x: Planet, y: Planet, hx: int, hy: int, **extra: MsgArg) -> Msg:
            return M(
                key,
                house=hx,
                lord=hx,
                planet=x.value,
                house2=hy,
                lord2=hy,
                planet2=y.value,
                **extra,
            )

        if "conjunct" in self.relations and ctx.sign[p] == ctx.sign[q]:
            return pair("lords_conjunct", p, q, h1, h2, sign=ctx.sign[p])
        if "exchange" in self.relations and _exchange(ctx, p, q):
            return pair("lords_exchange", p, q, h1, h2)
        if "placement_aspect" in self.relations:
            for x, y, hx, hy in ((p, q, h1, h2), (q, p, h2, h1)):
                if SIGN_LORDS[ctx.sign[x]] == y and ctx.sign[x] in ctx.aspected_signs(y):
                    return pair("lords_placement_aspect", x, y, hx, hy, sign=ctx.sign[x])
        if (
            "aspect" in self.relations
            and ctx.sign[q] in ctx.aspected_signs(p)
            and ctx.sign[p] in ctx.aspected_signs(q)
        ):
            return pair("lords_aspect", p, q, h1, h2)
        return None

    def evaluate(self, ctx: Context) -> Match:
        p, q = ctx.house_lord(self.houses[0]), ctx.house_lord(self.houses[1])
        h1, h2 = self.houses
        if p == q:
            if not self.same_planet:
                return Match.no()
            msg = M("lords_same_planet", planet=p.value, house=h1, house2=h2, lord=h1, lord2=h2)
            return Match(True, frozenset({p}), (msg,))
        reason = self._relation(ctx, p, q, h1, h2)
        return Match(True, frozenset({p, q}), (reason,)) if reason else Match.no()

    def describe(self) -> Msg:
        h1, h2 = self.houses
        return M(
            "d.lords_related",
            house=h1,
            house2=h2,
            lord=h1,
            lord2=h2,
            relations=sorted(self.relations),
        )


# -- quality predicates ----------------------------------------------------------------

_DIGNITIES = tuple(d.value for d in Dignity)


@predicate("dignity_is", "planet", "dignity")
@dataclass(frozen=True)
class DignityIs(Node):
    planet: str
    dignities: frozenset[str]

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.planet() or "", a.choices("dignity", _DIGNITIES))

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        d = ctx.dignity(p)
        if d is None or d.value not in self.dignities:
            return Match.no()
        return Match(True, frozenset({p}), (M("dignity_is", planet=p.value, dignity=d.value),))

    def describe(self) -> Msg:
        return M("d.dignity_is", ref_planet=self.planet, dignities=sorted(self.dignities))


@predicate("not_combust", "planet")
@dataclass(frozen=True)
class NotCombust(Node):
    planet: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.planet() or "")

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        if ctx.combust(p):
            return Match.no()
        return Match(True, frozenset(), (M("not_combust", planet=p.value),))

    def describe(self) -> Msg:
        return M("d.not_combust", ref_planet=self.planet)

    def negated(self) -> Msg:
        return M("d.combust", ref_planet=self.planet)


@predicate("not_retrograde", "planet")
@dataclass(frozen=True)
class NotRetrograde(Node):
    planet: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.planet() or "")

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        if ctx.retrograde(p):
            return Match.no()
        return Match(True, frozenset(), (M("not_retrograde", planet=p.value),))

    def describe(self) -> Msg:
        return M("d.not_retrograde", ref_planet=self.planet)

    def negated(self) -> Msg:
        return M("d.retrograde", ref_planet=self.planet)


def _who(ctx: Context, by: str | frozenset[str]) -> Callable[[Planet], bool]:
    if by == "any":
        return lambda p: True
    if by == "benefic":
        return ctx.is_benefic
    if by == "malefic":
        return ctx.is_malefic
    allowed = {ctx.resolve(t) for t in by}
    return lambda p: p in allowed


def _parse_by(a: _Args) -> str | frozenset[str]:
    v = a.raw.get("by", "any")
    if v in ("any", "benefic", "malefic"):
        return str(v)
    if isinstance(v, list):
        return frozenset(_token(x, f"{a.path}.by[{i}]") for i, x in enumerate(v))
    raise RuleError(f"{a.path}.by: must be any, benefic, malefic or a list of planets")


def _exclude(a: _Args) -> frozenset[Planet]:
    v = a.raw.get("exclude", [])
    if not isinstance(v, list):
        raise RuleError(f"{a.path}.exclude: must be a list of planets")
    return frozenset(Planet(_token(x, f"{a.path}.exclude[{i}]")) for i, x in enumerate(v))


@predicate("house_occupied", "house", "from", "by", "exclude")
@dataclass(frozen=True)
class HouseOccupied(Node):
    houses: frozenset[int]
    ref: str
    by: str | frozenset[str]
    exclude: frozenset[Planet]

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.ints("house", 1, 12), a.ref(), _parse_by(a), _exclude(a))

    def evaluate(self, ctx: Context) -> Match:
        ok = _who(ctx, self.by)
        found = [
            (h, p)
            for h in sorted(self.houses)
            for p in ctx.occupants(h, self.ref)
            if p not in self.exclude and ok(p)
        ]
        if not found:
            return Match.no()
        items = [M("occupant", planet=p.value, house=h) for h, p in found]
        return Match(
            True, frozenset(p for _, p in found), (M("house_occupied", items=items, ref=self.ref),)
        )

    def describe(self) -> Msg:
        if isinstance(self.by, str):
            return M("d.house_occupied_kind", houses=_hs(self.houses), ref=self.ref, okind=self.by)
        return M(
            "d.house_occupied_by",
            houses=_hs(self.houses),
            ref=self.ref,
            refs=sorted(self.by),
        )


@predicate("house_empty", "house", "from", "exclude")
@dataclass(frozen=True)
class HouseEmpty(Node):
    houses: frozenset[int]
    ref: str
    exclude: frozenset[Planet]

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.ints("house", 1, 12), a.ref(), _exclude(a))

    def evaluate(self, ctx: Context) -> Match:
        for h in self.houses:
            if [p for p in ctx.occupants(h, self.ref) if p not in self.exclude]:
                return Match.no()
        if self.exclude:
            msg = M(
                "house_empty_ignoring",
                houses=_hs(self.houses),
                ref=self.ref,
                planets=[p.value for p in sorted(self.exclude)],
            )
        else:
            msg = M("house_empty", houses=_hs(self.houses), ref=self.ref)
        return Match(True, frozenset(), (msg,))

    def describe(self) -> Msg:
        return M("house_empty", houses=_hs(self.houses), ref=self.ref)


def _own_or_exalted(planet: Planet, sign: int) -> str | None:
    if planet in EXALTATION and EXALTATION[planet][0] == sign:
        return "exalted"
    if SIGN_LORDS.get(sign) == planet:
        return "own_sign"
    return None


@predicate("varga_sign", "planet", "division", "sign", "dignity", "same_as_d1")
@dataclass(frozen=True)
class VargaSign(Node):
    planet: str
    division: int
    signs: frozenset[int]
    dignities: frozenset[str]
    same_as_d1: bool

    @classmethod
    def parse(cls, a: _Args) -> Node:
        div = a.int("division", 1, 60)
        if div not in (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60):
            raise RuleError(f"{a.path}.division: unsupported varga D{div}")
        signs = a.ints("sign", 1, 12, required=False)
        dign = a.choices("dignity", ("own_sign", "exalted")) if "dignity" in a.raw else frozenset()
        same = a.boolean("same_as_d1", False)
        if not (signs or dign or same):
            raise RuleError(f"{a.path}: give sign, dignity or same_as_d1")
        return cls(a.planet(allow_lagna=True) or "", div, signs, dign, same)

    def evaluate(self, ctx: Context) -> Match:
        vc = ctx.varga(self.division)
        if self.planet == "lagna":
            sign, d1, p = vc.lagna.sign, ctx.lagna_sign, None
        else:
            p = ctx.resolve(self.planet)
            sign, d1 = vc.planet(p).sign, ctx.sign[p]
        if self.signs and sign not in self.signs:
            return Match.no()
        if self.same_as_d1 and sign != d1:
            return Match.no()
        if self.dignities and (p is None or _own_or_exalted(p, sign) not in self.dignities):
            return Match.no()
        msg = (
            M("varga_sign_lagna", sign=sign, division=self.division)
            if p is None
            else M("varga_sign", planet=p.value, sign=sign, division=self.division)
        )
        return Match(True, frozenset({p} if p else set()), (msg,))

    def describe(self) -> Msg:
        return M("d.varga_sign", ref_who=self.planet, division=self.division)


@predicate("strength_above", "planet", "bindus", "house", "from", "sav")
@dataclass(frozen=True)
class StrengthAbove(Node):
    planet: str | None
    bindus: int | None
    house: int | None
    ref: str
    sav: int | None

    @classmethod
    def parse(cls, a: _Args) -> Node:
        if "planet" in a.raw:
            p = a.planet()
            if p in ("rahu", "ketu"):
                raise RuleError(f"{a.path}.planet: Rahu/Ketu have no Ashtakavarga")
            return cls(p, a.int("bindus", 0, 8), None, "lagna", None)
        return cls(None, None, a.int("house", 1, 12), a.ref(), a.int("sav", 0, 56))

    def evaluate(self, ctx: Context) -> Match:
        av = ctx.ashtakavarga
        if self.planet is not None and self.bindus is not None:
            p = ctx.resolve(self.planet)
            if p not in av.bhinnashtakavarga:
                return Match.no()
            b = av.bhinnashtakavarga[p][ctx.sign[p] - 1]
            if b < self.bindus:
                return Match.no()
            return Match(True, frozenset({p}), (M("bav_bindus", planet=p.value, n=b),))
        assert self.house is not None and self.sav is not None  # noqa: S101
        sign = ctx.house_sign(self.house, self.ref)
        s = av.sarvashtakavarga[sign - 1]
        if s < self.sav:
            return Match.no()
        return Match(True, frozenset(), (M("sav_bindus", house=self.house, n=s),))

    def describe(self) -> Msg:
        return M("d.strength_above")


# -- composite classical predicates -----------------------------------------------------


@predicate("neecha_bhanga", "planet")
@dataclass(frozen=True)
class NeechaBhanga(Node):
    """Debilitated planet whose debilitation is cancelled when any of these
    holds (Phaladeepika and BPHS, Neecha Bhanga conditions):

    * the lord of its debilitation sign is in a kendra from the Lagna or Moon;
    * the lord of its exaltation sign is in a kendra from the Lagna or Moon;
    * the planet exalted in its debilitation sign is in a kendra from the
      Lagna or Moon (e.g. Saturn, exalted in Libra, for a debilitated Sun);
    * it is aspected by the lord of its debilitation sign;
    * it exchanges signs with the lord of its debilitation sign;
    * it is exalted in the Navamsa.
    """

    planet: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        p = a.planet()
        if p not in {x.value for x in SEVEN}:
            raise RuleError(f"{a.path}.planet: must be one of the seven planets")
        return cls(p or "")

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        if ctx.dignity(p) is not Dignity.DEBILITATED:
            return Match.no()
        here = ctx.sign[p]
        reasons = [M("nb.debilitated", planet=p.value, sign=here)]
        kendra = HOUSE_TYPES["kendra"]
        deb_lord = SIGN_LORDS[here]
        ex_lord = SIGN_LORDS[EXALTATION[p][0]]
        exalted_here = [q for q, (sign, _, _) in EXALTATION.items() if sign == here]
        cancel: list[Msg] = []
        candidates = [(deb_lord, "nb.deb_lord_kendra"), (ex_lord, "nb.ex_lord_kendra")] + [
            (q, "nb.exalted_here_kendra") for q in exalted_here
        ]
        for lord, key in candidates:
            for ref in ("lagna", "moon"):
                if ctx.house_of(lord, ref) in kendra:
                    cancel.append(M(key, planet=lord.value, ref=ref, sign=here))
                    break
        if deb_lord != p and here in ctx.aspected_signs(deb_lord):
            cancel.append(M("nb.aspected_by_dispositor", planet=p.value, planet2=deb_lord.value))
        if _exchange(ctx, p, deb_lord):
            cancel.append(M("nb.exchange", planet=p.value, planet2=deb_lord.value))
        if ctx.varga(9).planet(p).sign == EXALTATION[p][0]:
            cancel.append(M("nb.navamsa_exalted", planet=p.value))
        if not cancel:
            return Match.no()
        return Match(True, frozenset({p}), tuple(reasons + cancel))

    def describe(self) -> Msg:
        return M("d.neecha_bhanga", ref_planet=self.planet)


@predicate("manglik", "state", "min_severity")
@dataclass(frozen=True)
class Manglik(Node):
    state: str
    min_severity: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(
            a.choice("state", ("present", "uncancelled", "cancelled"), "present"),
            a.choice("min_severity", ("mild", "strong"), "mild"),
        )

    def evaluate(self, ctx: Context) -> Match:
        m = ctx.manglik
        if not m.present or (self.min_severity == "strong" and m.severity != "strong"):
            return Match.no()
        if (self.state == "uncancelled" and m.cancelled) or (
            self.state == "cancelled" and not m.cancelled
        ):
            return Match.no()
        refs = [M("manglik_ref", mref=r, n=m.mars_houses[r]) for r in m.from_references]
        return Match(True, frozenset({Planet.MARS}), (M("manglik", all=refs),))

    def describe(self) -> Msg:
        return M("d.manglik")


@predicate("kaal_sarp", "rahu_house", "direction")
@dataclass(frozen=True)
class KaalSarp(Node):
    """All seven planets within the half of the zodiac running from Rahu to
    Ketu in zodiacal order (Kaal Sarp), or from Ketu to Rahu (Kaal Amrit),
    by longitude. With the setting ``kaal_sarp_partial``, one planet may be
    outside."""

    rahu_house: int | None
    direction: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(
            a.int("rahu_house", 1, 12) if "rahu_house" in a.raw else None,
            a.choice("direction", ("rahu_to_ketu", "ketu_to_rahu"), "rahu_to_ketu"),
        )

    def evaluate(self, ctx: Context) -> Match:
        rahu = ctx.longitude[Planet.RAHU]
        ahead = [((ctx.longitude[p] - rahu) % 360.0) < 180.0 for p in SEVEN]
        inside = ahead.count(True) if self.direction == "rahu_to_ketu" else ahead.count(False)
        outside = len(SEVEN) - inside
        allowed = 1 if ctx.settings.kaal_sarp_partial else 0
        if outside > allowed:
            return Match.no()
        h = ctx.house_of(Planet.RAHU)
        if self.rahu_house is not None and h != self.rahu_house:
            return Match.no()
        kind = "full" if outside == 0 else "partial"
        return Match(
            True,
            frozenset({Planet.RAHU, Planet.KETU}),
            (M(f"kaal_sarp.{kind}_{self.direction}", house=h),),
        )

    def describe(self) -> Msg:
        return M("d.kaal_sarp")


@predicate("nakshatra_in", "planet", "nakshatras", "padas")
@dataclass(frozen=True)
class NakshatraIn(Node):
    """A planet in one of the listed nakshatras (1-27), optionally only in
    the listed padas (e.g. Gandmool: the Moon in a nakshatra at a junction
    of water and fire signs)."""

    planet: str
    nakshatras: frozenset[int]
    padas: frozenset[int] | None

    @classmethod
    def parse(cls, a: _Args) -> Node:
        ns = a.raw.get("nakshatras")
        if not (
            isinstance(ns, list) and ns and all(isinstance(n, int) and 1 <= n <= 27 for n in ns)
        ):
            raise RuleError(f"{a.path}.nakshatras: a list of nakshatra numbers 1-27")
        padas = a.raw.get("padas")
        if padas is not None and not (
            isinstance(padas, list) and all(isinstance(n, int) and 1 <= n <= 4 for n in padas)
        ):
            raise RuleError(f"{a.path}.padas: a list of padas 1-4")
        return cls(a.planet() or "", frozenset(ns), frozenset(padas) if padas else None)

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        pp = ctx.chart.planet(p)
        if pp.nakshatra not in self.nakshatras:
            return Match.no()
        if self.padas is not None and pp.pada not in self.padas:
            return Match.no()
        return Match(
            True,
            frozenset({p}),
            (M("nakshatra_in", planet=p.value, nakshatra=pp.nakshatra, pada=pp.pada),),
        )

    def describe(self) -> Msg:
        return M("d.nakshatra_in", ref_planet=self.planet, nakshatras=sorted(self.nakshatras))


PARIVARTANA_KINDS = ("maha", "khala", "dainya")


def parivartana_kind(h1: int, h2: int) -> str:
    """Phaladeepika 6: Dainya when a 6th, 8th or 12th lord is involved;
    otherwise Khala when a 3rd lord is involved; otherwise Maha."""
    if {h1, h2} & {6, 8, 12}:
        return "dainya"
    if 3 in (h1, h2):
        return "khala"
    return "maha"


@predicate("parivartana", "kind")
@dataclass(frozen=True)
class Parivartana(Node):
    """Two of the seven planets in each other's signs (sign exchange), of
    the given kind by the houses involved (from the Lagna)."""

    kind: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.choice("kind", PARIVARTANA_KINDS, "maha"))

    def evaluate(self, ctx: Context) -> Match:
        found = []
        for i, p in enumerate(SEVEN):
            for q in SEVEN[i + 1 :]:
                if not _exchange(ctx, p, q):
                    continue
                h1, h2 = ctx.house_of(p), ctx.house_of(q)
                if parivartana_kind(h1, h2) == self.kind:
                    found.append((p, q, h1, h2))
        if not found:
            return Match.no()
        msgs = tuple(
            M("parivartana", planet=p.value, planet2=q.value, house=h1, house2=h2,
              pkind=self.kind)  # fmt: skip
            for p, q, h1, h2 in found
        )
        return Match(True, frozenset(x for p, q, _a, _b in found for x in (p, q)), msgs)

    def describe(self) -> Msg:
        return M("d.parivartana", pkind=self.kind)


_DUSTHANAS = (6, 8, 12)


@predicate("associated_with_lords", "planet", "houses", "include_lagna_lord")
@dataclass(frozen=True)
class AssociatedWithLords(Node):
    """``planet`` is conjunct with, or aspected by, a lord of one of ``houses``.
    Lords that also own a dusthana (6/8/12) are ignored, except the Lagna lord
    when ``include_lagna_lord`` is true (default)."""

    planet: str
    houses: frozenset[int]
    include_lagna_lord: bool

    @classmethod
    def parse(cls, a: _Args) -> Node:
        return cls(a.planet() or "", a.ints("houses", 1, 12), a.boolean("include_lagna_lord", True))

    def evaluate(self, ctx: Context) -> Match:
        p = ctx.resolve(self.planet)
        dusthana_owners = {ctx.house_lord(h) for h in _DUSTHANAS}
        lords = {ctx.house_lord(h) for h in self.houses} - dusthana_owners
        if self.include_lagna_lord:
            lords.add(ctx.house_lord(1))
        found: list[Msg] = []
        for q in sorted(lords - {p}):
            if ctx.sign[q] == ctx.sign[p]:
                found.append(M("with_planet", planet=p.value, planet2=q.value))
            elif ctx.sign[p] in ctx.aspected_signs(q):
                found.append(M("aspected_by", planet=p.value, planet2=q.value))
        if not found:
            return Match.no()
        return Match(True, frozenset(), tuple(found))

    def describe(self) -> Msg:
        return M("d.associated_with_lords", ref_planet=self.planet)


@predicate("setting_enabled", "name")
@dataclass(frozen=True)
class SettingEnabled(Node):
    setting: str

    @classmethod
    def parse(cls, a: _Args) -> Node:
        from rules.models import RuleSettings

        return cls(a.choice("name", RuleSettings.model_fields))

    def evaluate(self, ctx: Context) -> Match:
        if not getattr(ctx.settings, self.setting):
            return Match.no()
        return Match(True, frozenset(), ())

    def describe(self) -> Msg:
        return M("d.setting_enabled", setting=self.setting)


# ---------------------------------------------------------------- parse


def parse_condition(raw: Any, path: str) -> Node:
    """Parse one condition mapping; raises RuleError with the path on problems."""
    if not isinstance(raw, dict) or len(raw) != 1:
        raise RuleError(f"{path}: a condition must be a mapping with exactly one key")
    ((key, value),) = raw.items()
    if key in ("all", "any", "none"):
        if not isinstance(value, list) or not value:
            raise RuleError(f"{path}.{key}: must be a non-empty list of conditions")
        children = tuple(parse_condition(c, f"{path}.{key}[{i}]") for i, c in enumerate(value))
        return {"all": All, "any": AnyOf, "none": NoneOf}[key](children)
    if key not in _PREDICATES:
        raise RuleError(f"{path}: unknown predicate {key!r}; known: {sorted(_PREDICATES)}")
    return _PREDICATES[key](_Args(value, f"{path}.{key}", _ALLOWED[key]))


# ---------------------------------------------------------------- library


@dataclass(frozen=True)
class CompiledRule:
    """A validated rule with parsed condition trees."""

    spec: Rule
    condition: Node
    cancellations: tuple[tuple[str, Node], ...]
    modifiers: tuple[tuple[str, Node, float], ...]
    yaml_source: str
    file: str


@dataclass
class Library:
    """All rules and remedies from rules/library."""

    version: str
    rules: list[CompiledRule]
    remedies: dict[str, Remedy] = field(default_factory=dict)

    def by_id(self) -> dict[str, CompiledRule]:
        return {r.spec.id: r for r in self.rules}


def _compile(raw: Any, file: str, index: int) -> CompiledRule:
    rid = raw.get("id", f"#{index}") if isinstance(raw, dict) else f"#{index}"
    where = f"{file}: rule '{rid}'"
    if not isinstance(raw, dict):
        raise RuleError(f"{where}: each rule must be a mapping")
    try:
        spec = Rule.model_validate(raw)
    except ValidationError as exc:
        first = exc.errors()[0]
        loc = ".".join(str(x) for x in first["loc"])
        raise RuleError(f"{where}: field '{loc}': {first['msg']}") from exc
    try:
        cond = parse_condition(spec.condition, "condition")
        cancels = []
        for i, c in enumerate(spec.cancellations):
            if set(c) != {"key", "condition"}:
                raise RuleError(f"cancellations[{i}]: needs exactly 'key' and 'condition'")
            cancels.append(
                (str(c["key"]), parse_condition(c["condition"], f"cancellations[{i}].condition"))
            )
        mods = []
        for i, m in enumerate(spec.strength_modifiers):
            if (
                set(m) != {"key", "when", "add"}
                or not isinstance(m["add"], int | float)
                or not -1 <= m["add"] <= 1
            ):
                raise RuleError(f"strength_modifiers[{i}]: needs 'key', 'when' and 'add' (-1..1)")
            mods.append(
                (
                    str(m["key"]),
                    parse_condition(m["when"], f"strength_modifiers[{i}].when"),
                    float(m["add"]),
                )
            )
    except RuleError as exc:
        raise RuleError(f"{where}: field '{exc}") from exc
    source = yaml.safe_dump(raw, sort_keys=False, allow_unicode=True)
    return CompiledRule(spec, cond, tuple(cancels), tuple(mods), source, file)


def load_library(directory: Path = LIBRARY_DIR) -> Library:
    """Load and validate every rules/library/*.yaml file."""
    manifest = directory / "_ruleset.yaml"
    if not manifest.is_file():
        raise RuleError(f"{manifest}: missing ruleset manifest")
    version = str(yaml.safe_load(manifest.read_text(encoding="utf-8"))["version"])
    rules: list[CompiledRule] = []
    remedies: dict[str, Remedy] = {}
    for path in sorted(directory.glob("*.yaml")):
        if path.name == "_ruleset.yaml":
            continue
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            raise RuleError(f"{path.name}: invalid YAML: {exc}") from exc
        if not isinstance(data, dict) or not set(data) <= {"rules", "remedies"}:
            raise RuleError(f"{path.name}: top level must have 'rules' and/or 'remedies'")
        for i, r in enumerate(data.get("remedies") or []):
            try:
                rem = Remedy.model_validate(r)
            except ValidationError as exc:
                raise RuleError(f"{path.name}: remedy #{i}: {exc.errors()[0]['msg']}") from exc
            remedies[rem.id] = rem
        rules += [_compile(r, path.name, i) for i, r in enumerate(data.get("rules") or [])]
    seen: dict[str, str] = {}
    for r in rules:
        if r.spec.id in seen:
            raise RuleError(
                f"{r.file}: rule '{r.spec.id}': duplicate id (also in {seen[r.spec.id]})"
            )
        seen[r.spec.id] = r.file
        missing = [k for k in r.spec.remedies if k not in remedies]
        if missing:
            raise RuleError(f"{r.file}: rule '{r.spec.id}': field 'remedies': unknown {missing}")
    return Library(version=version, rules=rules, remedies=remedies)
