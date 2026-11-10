"""API access to the i18n layer (``content.i18n``).

Kept as a thin re-export so routers, the console and tests keep one import
path. Missing language or key falls back to English and is logged once; it
never raises (CLAUDE.md Part 3, rule 6).
"""

from __future__ import annotations

from content.i18n import DEFAULT_LANGUAGE, catalog, negotiate_language, t

__all__ = ["DEFAULT_LANGUAGE", "negotiate_language", "served_languages", "t"]


def served_languages() -> list[str]:
    """Languages the API answers in (non-planned entries with a pack)."""
    return catalog().served()
