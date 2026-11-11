"""Interpretation templates: Jinja2 strings in YAML packs per language.

Layout (``content/templates``)::

    _meta.yaml                 template_version
    <lang>/rules.yaml          per rule (or rule group): meaning variants, optional
                               strength-specific overrides
    <lang>/frames.yaml         strength-aware frames per group (strong / moderate /
                               weak / cancelled) that wrap a rule's meaning
    <lang>/life_areas.yaml     life-area summaries per score band
    <lang>/periods.yaml        period intros (daily ... yearly) per score band

Every entry is a list of at least three variants. The variant is chosen
deterministically from ``sha256(seed | date | key | part)``, where the seed is
the user id or the Moon sign, so repeat reads are stable while days differ.

Templates are filled only with engine facts, already localised (planet and
sign names, house ordinals, topics, dates, scores, strength words). The set of
variables each kind may use is fixed in ``ALLOWED_VARS`` and checked
statically (``undeclared_variables``) in CI. Rendering uses Jinja2's
immutable sandbox and never raises: a broken or missing translation falls
back to English, and a broken English template to a neutral sentence.
"""

from __future__ import annotations

import hashlib
import logging
import threading
from collections.abc import Mapping
from functools import cached_property
from pathlib import Path
from typing import Any

import yaml
from jinja2 import StrictUndefined, TemplateError, meta
from jinja2.sandbox import ImmutableSandboxedEnvironment

from content.i18n import DEFAULT_LANGUAGE, Catalog, catalog
from content.text import nfc

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
KINDS = ("rules", "frames", "life_areas", "periods", "horoscope", "questions")
MIN_VARIANTS = 3
STRENGTH_LEVELS = ("strong", "moderate", "weak")
LEVELS = (*STRENGTH_LEVELS, "cancelled")
BANDS = ("low", "mixed", "good", "strong")
PERIODS = ("daily", "weekly", "monthly", "quarterly", "yearly")

# Variables the engine provides to each kind of template (static check).
RULE_VARS = frozenset(
    {
        "name",  # localised rule name
        "planet",  # first planet involved
        "planets",  # all planets involved, as a localised list
        "planet_drive",  # what the first planet represents
        "house",  # house ordinal (placement house, or first house of a lord pair)
        "house_topic",
        "house2",  # second house ordinal (lord placed in / second lord)
        "house2_topic",
        "lord",  # name of the lord of `house` ("10th lord" / "दशमेश")
        "lord2",
        "sign",  # sign of the first planet
        "areas",  # life areas as a localised list
    }
)
FRAME_VARS = RULE_VARS | {"meaning", "strength_word", "cancel_reasons"}
AREA_VARS = frozenset({"area", "score"})
PERIOD_VARS = frozenset({"period", "score", "date"})
# Horoscope sentences (horoscope/builder.py): `when` is "today" / "this week" ...
HOROSCOPE_VARS = frozenset(
    {"when", "area", "planet", "sign", "date", "span", "phase", "lord", "house"}
)
# Question answers (horoscope/questions/answer.py): `period` is a month range
# ("March 2027 – August 2027"), `topic` the lower-case topic phrase.
QUESTION_VARS = frozenset(
    {"topic", "period", "months", "planet", "maha", "antar", "role", "house", "ref",
     "sign", "count", "rule", "start"}
)  # fmt: skip
# A rule entry's own per-level texts (strong/moderate/weak/cancelled) get the
# frame context without `meaning`.
RULE_LEVEL_VARS = FRAME_VARS - {"meaning"}
ALLOWED_VARS: dict[str, frozenset[str]] = {
    "rules": RULE_VARS,
    "frames": FRAME_VARS,
    "life_areas": AREA_VARS,
    "periods": PERIOD_VARS,
    "horoscope": HOROSCOPE_VARS,
    "questions": QUESTION_VARS,
}

logger = logging.getLogger(__name__)

_ENV = ImmutableSandboxedEnvironment(
    autoescape=False,
    undefined=StrictUndefined,
    keep_trailing_newline=False,
)


def strength_level(strength: float) -> str:
    """0-1 strength → strong (≥ 0.66) / moderate (≥ 0.4) / weak."""
    if strength >= 0.66:
        return "strong"
    if strength >= 0.4:
        return "moderate"
    return "weak"


def score_band(score: float) -> str:
    """0-100 score → low (< 40) / mixed (< 60) / good (< 75) / strong."""
    if score < 40:
        return "low"
    if score < 60:
        return "mixed"
    if score < 75:
        return "good"
    return "strong"


def pick(options: list[str], *parts: object) -> str:
    """Deterministic variant: same parts → same choice."""
    digest = hashlib.sha256("|".join(str(p) for p in parts).encode()).digest()
    return options[int.from_bytes(digest[:8], "big") % len(options)]


def undeclared_variables(source: str) -> set[str]:
    """Variables a template references (raises jinja2.TemplateSyntaxError)."""
    return set(meta.find_undeclared_variables(_ENV.parse(source)))


class TemplateStore:
    """Template packs under one directory, with English fallback."""

    def __init__(self, root: Path = TEMPLATES_DIR, i18n: Catalog | None = None) -> None:
        self.root = root
        self._i18n = i18n
        self._packs: dict[tuple[str, str], dict[str, Any]] = {}
        self._lock = threading.Lock()

    @property
    def i18n(self) -> Catalog:
        return self._i18n or catalog()

    @cached_property
    def version(self) -> str:
        path = self.root / "_meta.yaml"
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            return str(data.get("version", "0.0.0"))
        except (OSError, yaml.YAMLError):
            return "0.0.0"

    def pack(self, lang: str, kind: str) -> dict[str, Any]:
        with self._lock:
            key = (lang, kind)
            if key not in self._packs:
                path = self.root / lang / f"{kind}.yaml"
                data: Any = {}
                if path.is_file():
                    try:
                        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
                    except (yaml.YAMLError, UnicodeDecodeError) as exc:
                        logger.error("template pack %s/%s unreadable: %s", lang, kind, exc)
                        data = {}
                self._packs[key] = data if isinstance(data, dict) else {}
            return self._packs[key]

    def languages(self) -> list[str]:
        return sorted(p.name for p in self.root.iterdir() if p.is_dir())

    def variants(self, lang: str, kind: str, key: str, part: str | None = None) -> list[str] | None:
        """Variants for ``key`` (optionally its ``part``) in exactly ``lang``."""
        entry = self.pack(lang, kind).get(key)
        if part is not None:
            entry = entry.get(part) if isinstance(entry, Mapping) else None
        if isinstance(entry, list) and entry and all(isinstance(x, str) for x in entry):
            return [nfc(x) for x in entry]
        return None

    def lookup(
        self, lang: str, kind: str, key: str, part: str | None = None
    ) -> tuple[str, list[str]] | None:
        """(language used, variants) via the fallback chain; records misses."""
        for code in Catalog.chain(lang):
            found = self.variants(code, kind, key, part)
            if found:
                if lang not in (code, DEFAULT_LANGUAGE):
                    self.i18n._miss(lang, f"template:{kind}:{key}" + (f".{part}" if part else ""))
                return code, found
        return None

    def render(
        self,
        lang: str,
        kind: str,
        key: str,
        part: str | None,
        context: Mapping[str, Any],
        seed: tuple[object, ...],
    ) -> str | None:
        """Render one chosen variant; English fallback on any template error."""
        found = self.lookup(lang, kind, key, part)
        if found is None:
            return None
        used, options = found
        source = pick(options, *seed, kind, key, part or "")
        try:
            return nfc(" ".join(_ENV.from_string(source).render(**context).split()))
        except (TemplateError, TypeError, ValueError) as exc:
            logger.warning("template %s:%s.%s (%s) failed: %s", kind, key, part, used, exc)
            if used != DEFAULT_LANGUAGE:
                return self.render(DEFAULT_LANGUAGE, kind, key, part, context, seed)
            return None


_DEFAULT: TemplateStore | None = None


def store() -> TemplateStore:
    """The process-wide template store for ``content/templates``."""
    global _DEFAULT  # noqa: PLW0603
    if _DEFAULT is None:
        _DEFAULT = TemplateStore()
    return _DEFAULT


def template_version() -> str:
    return store().version
