"""Render :class:`rules.models.Msg` (key + typed arguments) in a language.

Argument names carry their type, so translators only see ``{planet}``,
``{house}`` and so on, already localised:

=================  ===========================================================
name (prefix)      becomes
=================  ===========================================================
``ref*``           reference: ``lagna`` / planet key / ``lord_of_<n>``
``refs``           list of references, joined with "and"
``planets``        list of planet keys, joined with "and"
``planet*``        planet name
``signs``          list of sign numbers, joined with "or"
``sign*``          sign name
``houses``         list of house numbers as ordinals, joined with "or"
``house*``         house ordinal ("10th" / "दशम")
``lord*``          house number → name of its lord ("10th lord" / "दशमेश")
``htype``          house type (kendra, trikona, dusthana, upachaya)
``dignities``      list of dignities, joined with "or"
``dignity``        dignity
``okind``          occupant kind (any, benefic, malefic)
``mref``           Manglik reference point (lagna, moon, venus)
``relations``      list of lord relations, joined with "and"
``setting``        rule setting name
``all`` / ``any``  list of messages joined with "and" / "or"
``items``          list of messages joined with "; "
``key*``           an i18n key, translated (e.g. ``tithi.shukla_panchami``)
``what``           nested message
anything else      unchanged (numbers stay numbers for ICU plurals)
=================  ===========================================================
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from content import i18n
from content.i18n import format_list, t
from rules.models import Msg


def ref(token: str, lang: str) -> str:
    """'the Lagna', 'the Moon', 'the lord of the 10th house' / 'लग्न', 'दशमेश'."""
    if token.startswith("lord_of_"):
        n = int(token.removeprefix("lord_of_"))
        return t("ref.lord_of", lang, house=i18n.house(n, lang), lord=t(f"house.lord.{n}", lang))
    return t(f"ref.{token}", lang)


def _messages(value: Any, lang: str) -> list[str]:
    return [render(m, lang) for m in value] if isinstance(value, list) else []


def _arg(name: str, value: Any, lang: str) -> Any:  # noqa: PLR0911, PLR0912 (one branch per type)
    if isinstance(value, Msg):
        return render(value, lang)
    if name == "items":
        return "; ".join(_messages(value, lang))
    if name == "all":
        return format_list(_messages(value, lang), lang, "and")
    if name == "any":
        return format_list(_messages(value, lang), lang, "or")
    if name == "refs":
        return format_list([ref(x, lang) for x in value], lang, "and")
    if name.startswith("key"):
        return t(str(value), lang)
    if name.startswith("ref"):
        return ref(str(value), lang)
    if name == "planets":
        return format_list([i18n.planet(x, lang) for x in value], lang, "and")
    if name.startswith("planet"):
        return i18n.planet(str(value), lang)
    if name == "signs":
        return format_list([i18n.sign(int(x), lang) for x in value], lang, "or")
    if name.startswith("sign"):
        return i18n.sign(int(value), lang)
    if name == "houses":
        return format_list([i18n.house(int(x), lang) for x in value], lang, "or")
    if name == "htype":
        return t(f"house_type_short.{value}", lang)
    if name.startswith("house"):
        return i18n.house(int(value), lang)
    if name.startswith("lord"):
        return t(f"house.lord.{int(value)}", lang)
    if name == "dignities":
        return format_list([t(f"dignity.{x}", lang) for x in value], lang, "or")
    if name == "dignity":
        return t(f"dignity.{value}", lang)
    if name == "okind":
        return t(f"occupant_kind.{value}", lang)
    if name == "mref":
        return t(f"manglik_reference.{value}", lang)
    if name == "relations":
        return format_list([t(f"relation.{x}", lang) for x in value], lang, "and")
    if name == "setting":
        return t(f"rule_setting.{value}", lang)
    if name == "nakshatras":
        return format_list([i18n.nakshatra(int(x), lang) for x in value], lang, "or")
    if name.startswith("nakshatra"):
        return i18n.nakshatra(int(value), lang)
    if name == "pkind":
        return t(f"parivartana_kind.{value}", lang)
    return value


def render(msg: Msg, lang: str) -> str:
    """Localised text of one message (English fallback, never raises)."""
    args = {name: _arg(name, value, lang) for name, value in msg.args.items()}
    return t(msg.key, lang, **args)


def render_all(msgs: Iterable[Msg], lang: str) -> list[str]:
    return [render(m, lang) for m in msgs]


def keys_used(msg: Msg) -> set[str]:
    """Every i18n key a message needs (for coverage tests)."""
    out = {msg.key}
    for value in msg.args.values():
        if isinstance(value, Msg):
            out |= keys_used(value)
        elif isinstance(value, list):
            for v in value:
                if isinstance(v, Msg):
                    out |= keys_used(v)
    return out
