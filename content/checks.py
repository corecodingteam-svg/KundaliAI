"""Content checks shared by ``scripts/i18n_check.py`` and the tests.

* key coverage: missing and extra keys per language versus English;
* untranslated strings (identical to English where a translation is expected);
* ICU argument mismatches versus English;
* templates: every variant parses, references only allowed variables, has at
  least 3 variants, and matches English structure;
* banned phrases in templates and prediction-like i18n strings.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from jinja2 import TemplateSyntaxError

from content.i18n import DEFAULT_LANGUAGE, Catalog
from content.icu import MessageSyntaxError, argument_names, parse
from content.templates import (
    ALLOWED_VARS,
    LEVELS,
    MIN_VARIANTS,
    RULE_LEVEL_VARS,
    TemplateStore,
    undeclared_variables,
)

SAFETY_FILE = Path(__file__).resolve().parent / "safety" / "banned_phrases.yaml"

# Keys whose value is legitimately the same in every language (codes, symbols,
# proper nouns written in Latin script in the source).
SAME_OK = re.compile(
    r"^(horoscope\.reason\.tithi|question\.month_range|console\.ask\.window_card|chart\.title|console\.horoscope_header|console\.(language|col\.id|csv_upload|d1_title|d9_title|mark\..*|"
    r"version\..*_raw)|list\..*|reason\.(all_of|list)|panchang\.hindu_date|"
    r"console\.(place_summary|yogini_label|utc_used_value|worst_value|profile_entry))$"
)


# Arguments that carry the same value in a different form, so a translation may
# use either: the house number as an ordinal ({house}) or as its lord's name
# ({lord}, e.g. Hindi दशमेश). See content.messages.
EQUIVALENT_ARGS = {"house": {"lord"}, "house2": {"lord2"}, "lord": {"house"}, "lord2": {"house2"}}
# Keys a language may add for its own grammar (e.g. list joiners).
LANGUAGE_ONLY = re.compile(r"^list\.(sep|and|or)$")


def args_compatible(translation: set[str], english: set[str]) -> bool:
    """Translation uses only arguments English provides (or their equivalents)
    and drops none of English's arguments without an equivalent."""
    available = set(english)
    for a in english:
        available |= EQUIVALENT_ARGS.get(a, set())
    if not translation <= available:
        return False
    return all(a in translation or EQUIVALENT_ARGS.get(a, set()) & translation for a in english)


@dataclass
class LangReport:
    """Findings for one language."""

    lang: str
    missing: list[str] = field(default_factory=list)
    extra: list[str] = field(default_factory=list)
    untranslated: list[str] = field(default_factory=list)
    arg_mismatch: list[str] = field(default_factory=list)
    syntax: list[str] = field(default_factory=list)
    template_missing: list[str] = field(default_factory=list)
    template_errors: list[str] = field(default_factory=list)
    banned: list[str] = field(default_factory=list)

    def errors(self, *, strict: bool) -> list[str]:
        """Problems that fail CI. ``strict`` (launched languages) also fails
        on missing keys and templates."""
        out = [f"extra key: {k}" for k in self.extra]
        out += [f"ICU syntax: {k}" for k in self.syntax]
        out += [f"arguments differ from English: {k}" for k in self.arg_mismatch]
        out += [f"template: {k}" for k in self.template_errors]
        out += [f"banned phrase: {k}" for k in self.banned]
        if strict:
            out += [f"missing key: {k}" for k in self.missing]
            out += [f"missing template: {k}" for k in self.template_missing]
        return out


def load_banned() -> tuple[dict[str, dict[str, list[str]]], list[str]]:
    data: dict[str, Any] = yaml.safe_load(SAFETY_FILE.read_text(encoding="utf-8")) or {}
    prefixes = list(data.pop("checked_i18n_prefixes", []))
    return data, prefixes


def banned_hits(text: str, lang: str, lists: dict[str, dict[str, list[str]]]) -> list[str]:
    """Banned phrases found in ``text`` (language list, else English)."""
    spec = lists.get(lang) or lists.get(lang.split("-")[0]) or lists.get(DEFAULT_LANGUAGE, {})
    low = text.lower()
    for ok in spec.get("allowed", []):
        low = low.replace(ok.lower(), " ")
    hits = []
    for phrase in spec.get("banned", []):
        p = phrase.lower()
        if p.isascii():
            if re.search(rf"(?<![a-z]){re.escape(p)}(?![a-z])", low):
                hits.append(phrase)
        elif p in low:
            hits.append(phrase)
    return hits


def _walk_templates(store: TemplateStore, lang: str) -> list[tuple[str, str, str, str]]:
    """(kind, key, part, source) for every variant in a language."""
    out = []
    for kind in ALLOWED_VARS:
        for key, entry in store.pack(lang, kind).items():
            if not isinstance(entry, dict):
                continue
            for part, variants in entry.items():
                if isinstance(variants, list):
                    out += [(kind, str(key), str(part), str(v)) for v in variants]
    return out


def _template_entries(store: TemplateStore, lang: str) -> dict[tuple[str, str, str], int]:
    out: dict[tuple[str, str, str], int] = {}
    for kind in ALLOWED_VARS:
        for key, entry in store.pack(lang, kind).items():
            if isinstance(entry, dict):
                for part, variants in entry.items():
                    if isinstance(variants, list):
                        out[(kind, str(key), str(part))] = len(variants)
                    elif part == "alias":
                        out[(kind, str(key), "alias")] = 1
    return out


def check_language(  # noqa: PLR0912 (one branch per check)
    lang: str, cat: Catalog, store: TemplateStore
) -> LangReport:
    """Compare one language with English."""
    rep = LangReport(lang)
    en, pack = cat.pack(DEFAULT_LANGUAGE), cat.pack(lang)
    lists, prefixes = load_banned()
    for key, value in pack.items():
        try:
            parse(value)
        except MessageSyntaxError:
            rep.syntax.append(key)
            continue
        if key not in en:
            if not LANGUAGE_ONLY.match(key):
                rep.extra.append(key)
            continue
        if lang != DEFAULT_LANGUAGE:
            try:
                if not args_compatible(argument_names(value), argument_names(en[key])):
                    rep.arg_mismatch.append(key)
            except MessageSyntaxError:
                pass
            if (
                value == en[key]
                and re.search(r"[A-Za-z]{3,}", value)
                and not SAME_OK.match(key)
                and cat.info(lang).script != "Latn"
            ):
                rep.untranslated.append(key)
        if any(key.startswith(p) for p in prefixes):
            rep.banned += [f"{key}: {h}" for h in banned_hits(value, lang, lists)]
    if lang != DEFAULT_LANGUAGE:
        rep.missing = sorted(k for k in en if k not in pack)

    # templates
    en_entries = _template_entries(store, DEFAULT_LANGUAGE)
    entries = _template_entries(store, lang)
    for (kind, key, part), n in entries.items():
        if part != "alias" and n < MIN_VARIANTS:
            rep.template_errors.append(f"{kind}:{key}.{part} has {n} variants (min {MIN_VARIANTS})")
        if (kind, key, part) not in en_entries and lang != DEFAULT_LANGUAGE:
            rep.template_errors.append(f"{kind}:{key}.{part} not in English")
    if lang != DEFAULT_LANGUAGE:
        rep.template_missing = sorted(
            f"{k}:{key}.{part}" for (k, key, part) in en_entries if (k, key, part) not in entries
        )
    for kind, key, part, src in _walk_templates(store, lang):
        allowed = RULE_LEVEL_VARS if kind == "rules" and part in LEVELS else ALLOWED_VARS[kind]
        try:
            bad = undeclared_variables(src) - allowed
        except TemplateSyntaxError as exc:
            rep.template_errors.append(f"{kind}:{key}.{part}: syntax error {exc.message}")
            continue
        if bad:
            rep.template_errors.append(f"{kind}:{key}.{part}: unknown variables {sorted(bad)}")
        rep.banned += [f"{kind}:{key}.{part}: {h}" for h in banned_hits(src, lang, lists)]
    return rep


def languages(cat: Catalog, store: TemplateStore) -> list[str]:
    packs = {p.name for p in cat.root.iterdir() if p.is_dir()}
    return sorted(packs | set(store.languages()))
