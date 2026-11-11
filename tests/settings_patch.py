"""Use a Settings object everywhere in the API for one test.

Modules bind ``get_settings`` at import time (``from api.settings import
get_settings``), so patching one module is not enough: this replaces the
binding in every loaded ``api.*``, ``db.*`` and ``tools.*`` module.
"""

from __future__ import annotations

import sys

import pytest

from api.settings import Settings, get_settings


def use_settings(monkeypatch: pytest.MonkeyPatch, settings: Settings) -> Settings:
    import api.account_services
    import api.auth
    import api.deps
    import api.middleware
    import api.ratelimit
    import api.user_services  # noqa: F401 (load before patching)

    def patched() -> Settings:
        return settings

    patched._test_settings = True  # type: ignore[attr-defined]
    for name, mod in list(sys.modules.items()):
        current = getattr(mod, "get_settings", None)
        if name.startswith(("api.", "db.", "tools.")) and (
            current is get_settings or getattr(current, "_test_settings", False)
        ):
            monkeypatch.setattr(mod, "get_settings", patched)
    return settings
