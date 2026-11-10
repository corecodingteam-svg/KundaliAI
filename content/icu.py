"""ICU MessageFormat (the subset we use), with Babel for plural rules and numbers.

Babel ships CLDR plural rules and number formatting but no MessageFormat
parser, so this module adds a small, safe one. Supported syntax::

    Hello {name}                                   simple argument
    {count, plural, one {# day} other {# days}}    plural (CLDR categories, =N, offset not supported)
    {n, selectordinal, one {#st} two {#nd} few {#rd} other {#th}}
    {gender, select, male {he} female {she} other {they}}
    {value, number}                                locale number
    '{literal}'  and  ''                           ICU apostrophe quoting

Formatting never raises: a malformed pattern or a missing argument is logged
and the raw pattern (or ``{name}``) is returned, so a broken translation can
never break a response (CLAUDE.md Part 3, rule 6).
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from typing import Any

from babel import Locale, UnknownLocaleError
from babel.numbers import format_decimal

logger = logging.getLogger(__name__)


class MessageSyntaxError(ValueError):
    """The pattern is not valid ICU MessageFormat."""


# ---------------------------------------------------------------- AST


@dataclass(frozen=True)
class _Text:
    value: str


@dataclass(frozen=True)
class _Arg:
    name: str
    kind: str | None  # None | number | plural | selectordinal | select
    options: tuple[tuple[str, tuple[Any, ...]], ...] = ()  # (selector, message nodes)


_Node = _Text | _Arg
_Pound = _Text("\x00#")  # placeholder for '#' inside plural branches


class _Parser:
    def __init__(self, pattern: str) -> None:
        self.s = pattern
        self.i = 0

    def parse(self) -> tuple[_Node, ...]:
        nodes = self._message(in_plural=False, depth=0)
        if self.i != len(self.s):
            raise MessageSyntaxError(f"unexpected '}}' at {self.i}")
        return nodes

    def _message(self, *, in_plural: bool, depth: int) -> tuple[_Node, ...]:
        out: list[_Node] = []
        buf: list[str] = []

        def flush() -> None:
            if buf:
                out.append(_Text("".join(buf)))
                buf.clear()

        s = self.s
        while self.i < len(s):
            ch = s[self.i]
            if ch == "'":
                nxt = s[self.i + 1] if self.i + 1 < len(s) else ""
                if nxt == "'":
                    buf.append("'")
                    self.i += 2
                    continue
                if nxt in "{}#" and nxt:
                    end = s.find("'", self.i + 1)
                    if end == -1:
                        end = len(s)
                    buf.append(s[self.i + 1 : end])
                    self.i = end + 1
                    continue
                buf.append("'")
                self.i += 1
            elif ch == "{":
                flush()
                out.append(self._argument(depth))
            elif ch == "}":
                if depth == 0:
                    raise MessageSyntaxError(f"unbalanced '}}' at {self.i}")
                break
            elif ch == "#" and in_plural:
                flush()
                out.append(_Pound)
                self.i += 1
            else:
                buf.append(ch)
                self.i += 1
        flush()
        return tuple(out)

    def _ws(self) -> None:
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def _word(self) -> str:
        self._ws()
        start = self.i
        while self.i < len(self.s) and (self.s[self.i].isalnum() or self.s[self.i] in "_=-."):
            self.i += 1
        if start == self.i:
            raise MessageSyntaxError(f"expected a name at {start}")
        return self.s[start : self.i]

    def _expect(self, ch: str) -> None:
        self._ws()
        if self.i >= len(self.s) or self.s[self.i] != ch:
            raise MessageSyntaxError(f"expected {ch!r} at {self.i}")
        self.i += 1

    def _argument(self, depth: int) -> _Arg:
        self._expect("{")
        name = self._word()
        self._ws()
        if self.s[self.i : self.i + 1] == "}":
            self.i += 1
            return _Arg(name, None)
        self._expect(",")
        kind = self._word()
        if kind not in ("number", "plural", "selectordinal", "select"):
            raise MessageSyntaxError(f"unsupported argument type {kind!r}")
        self._ws()
        if kind == "number":
            self._expect("}")
            return _Arg(name, kind)
        self._expect(",")
        options: list[tuple[str, tuple[Any, ...]]] = []
        while True:
            self._ws()
            if self.s[self.i : self.i + 1] == "}":
                self.i += 1
                break
            selector = self._word()
            self._expect("{")
            body = self._message(in_plural=kind != "select", depth=depth + 1)
            self._expect("}")
            options.append((selector, body))
        if not any(sel == "other" for sel, _ in options):
            raise MessageSyntaxError(f"{kind} argument {name!r} needs an 'other' branch")
        return _Arg(name, kind, tuple(options))


@lru_cache(maxsize=4096)
def parse(pattern: str) -> tuple[_Node, ...]:
    """Parse (cached). Raises MessageSyntaxError."""
    return _Parser(pattern).parse()


def argument_names(pattern: str) -> set[str]:
    """Names of all arguments used in a pattern (for translation checks)."""
    names: set[str] = set()

    def walk(nodes: tuple[Any, ...]) -> None:
        for n in nodes:
            if isinstance(n, _Arg):
                names.add(n.name)
                for _, body in n.options:
                    walk(body)

    walk(parse(pattern))
    return names


# ---------------------------------------------------------------- formatting


@lru_cache(maxsize=256)
def babel_locale(tag: str) -> Locale:
    """Babel locale for a BCP-47 tag, falling back to the base language, then English."""
    for candidate in (tag.replace("-", "_"), tag.split("-")[0]):
        try:
            return Locale.parse(candidate)
        except (UnknownLocaleError, ValueError):
            continue
    return Locale.parse("en")


def _number(value: Any) -> Decimal | int | float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int | float | Decimal):
        return value
    try:
        return Decimal(str(value))
    except ArithmeticError:
        return None


def _format_number(value: Any, locale: Locale) -> str:
    num = _number(value)
    if num is None:
        return str(value)
    return format_decimal(num, locale=locale, decimal_quantization=False, group_separator=False)


def _plural_category(value: Any, locale: Locale, ordinal: bool) -> str:
    num = _number(value)
    if num is None:
        return "other"
    rule = locale.ordinal_form if ordinal else locale.plural_form
    try:
        return str(rule(num))
    except (TypeError, ValueError):
        return "other"


def _render(nodes: tuple[Any, ...], args: Mapping[str, Any], locale: Locale, pound: str) -> str:
    out: list[str] = []
    for n in nodes:
        if isinstance(n, _Text):
            out.append(pound if n is _Pound or n == _Pound else n.value)
            continue
        if n.name not in args:
            logger.warning("message argument %r missing", n.name)
            out.append("{" + n.name + "}")
            continue
        value = args[n.name]
        if n.kind is None:
            out.append(str(value))
        elif n.kind == "number":
            out.append(_format_number(value, locale))
        elif n.kind == "select":
            branches: dict[str, tuple[Any, ...]] = dict(n.options)
            body = branches.get(str(value), branches["other"])
            out.append(_render(body, args, locale, pound))
        else:
            branches = dict(n.options)
            exact = f"={value}" if _number(value) is not None else None
            if exact is not None and exact in branches:
                body = branches[exact]
            else:
                cat = _plural_category(value, locale, n.kind == "selectordinal")
                body = branches.get(cat, branches["other"])
            out.append(_render(body, args, locale, _format_number(value, locale)))
    return "".join(out)


def format_message(pattern: str, args: Mapping[str, Any] | None, locale: str = "en") -> str:
    """Format an ICU pattern. Never raises: on a syntax error the pattern is
    returned unchanged and a warning logged."""
    try:
        nodes = parse(pattern)
    except MessageSyntaxError as exc:
        logger.warning("bad ICU message (%s): %r", exc, pattern[:80])
        return pattern
    return _render(nodes, args or {}, babel_locale(locale), "#")
