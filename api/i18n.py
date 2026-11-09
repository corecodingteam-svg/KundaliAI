"""Minimal message lookup for API-level strings (error titles, disclaimer).

Reads ``content/i18n/{lang}.yaml``. Missing language or key falls back to
English and logs a warning; never raises (CLAUDE.md Part 3, rule 6). The full
i18n layer (ICU messages, plurals, names) arrives in Stage 5 and will replace
this module behind the same ``t()`` call.
"""

from __future__ import annotations

import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

I18N_DIR = Path(__file__).resolve().parent.parent / "content" / "i18n"
DEFAULT_LANGUAGE = "en"
SUPPORTED_LANGUAGES = ("en", "hi")

logger = logging.getLogger(__name__)


@lru_cache(maxsize=64)
def _pack(lang: str) -> dict[str, Any]:
    path = I18N_DIR / f"{lang}.yaml"
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data if isinstance(data, dict) else {}


def _lookup(pack: dict[str, Any], key: str) -> str | None:
    node: Any = pack
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node if isinstance(node, str) else None


def t(key: str, lang: str = DEFAULT_LANGUAGE) -> str:
    """Translate ``key`` (dotted path) into ``lang`` with English fallback."""
    value = _lookup(_pack(lang), key)
    if value is not None:
        return value
    if lang != DEFAULT_LANGUAGE:
        logger.warning("missing translation key=%s lang=%s", key, lang)
    return _lookup(_pack(DEFAULT_LANGUAGE), key) or key


def negotiate_language(accept_language: str | None) -> str:
    """Pick the best supported language from an Accept-Language header."""
    if not accept_language:
        return DEFAULT_LANGUAGE
    choices: list[tuple[float, int, str]] = []
    for i, item in enumerate(accept_language.split(",")):
        parts = item.strip().split(";")
        tag = parts[0].strip().lower()
        q = 1.0
        for param in parts[1:]:
            name, _, val = param.strip().partition("=")
            if name == "q":
                try:
                    q = float(val)
                except ValueError:
                    q = 0.0
        primary = tag.split("-")[0]
        if primary in SUPPORTED_LANGUAGES and q > 0:
            choices.append((-q, i, primary))
    return min(choices)[2] if choices else DEFAULT_LANGUAGE
