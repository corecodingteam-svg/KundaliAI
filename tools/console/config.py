"""Console configuration from environment variables.

KUNDALI_API_URL              API base URL (default http://127.0.0.1:8000)
KUNDALI_CONSOLE_AUTH         firebase | env (default: env in dev, firebase elsewhere)
KUNDALI_FIREBASE_WEB_API_KEY Firebase Web API key (firebase mode; a public identifier)
KUNDALI_CONSOLE_API_TOKEN    env mode (local dev only): shared secret sent as
                             X-Console-Token (tester role)
KUNDALI_CONSOLE_USERS        env mode: tester logins "name:<pbkdf2 hash>;name2:<hash>"
                             (create hashes with scripts/console_user.py)
KUNDALI_ENV                  dev | staging (the console refuses to run in prod)
KUNDALI_DATABASE_URL         for test profiles, review notes, golden runs
KUNDALI_GOLDEN_DIR           golden reference folder (default tests/golden)
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ALLOWED_ENVS = ("dev", "staging")


@dataclass(frozen=True)
class ConsoleConfig:
    """Resolved console settings."""

    api_url: str
    api_token: str | None
    users: dict[str, str] = field(default_factory=dict)
    env: str = "dev"
    auth_mode: str = "env"  # firebase | env (env: local development only)
    firebase_web_api_key: str | None = None
    database_url: str | None = None
    golden_dir: Path = ROOT / "tests" / "golden"


def parse_users(raw: str | None) -> dict[str, str]:
    """'alice:hash;bob:hash' -> {'alice': 'hash', ...}."""
    users: dict[str, str] = {}
    for entry in (raw or "").split(";"):
        item = entry.strip()
        if not item:
            continue
        name, sep, encoded = item.partition(":")
        if not sep or not name.strip() or not encoded.strip():
            raise ValueError("KUNDALI_CONSOLE_USERS entries must look like name:hash")
        users[name.strip()] = encoded.strip()
    return users


def load_config() -> ConsoleConfig:
    """Read the console configuration from the environment."""
    env = os.environ.get("KUNDALI_ENV", "dev")
    return ConsoleConfig(
        auth_mode=os.environ.get("KUNDALI_CONSOLE_AUTH") or ("env" if env == "dev" else "firebase"),
        firebase_web_api_key=os.environ.get("KUNDALI_FIREBASE_WEB_API_KEY") or None,
        api_url=os.environ.get("KUNDALI_API_URL", "http://127.0.0.1:8000").rstrip("/"),
        api_token=os.environ.get("KUNDALI_CONSOLE_API_TOKEN") or None,
        users=parse_users(os.environ.get("KUNDALI_CONSOLE_USERS")),
        env=env,
        database_url=os.environ.get("KUNDALI_DATABASE_URL") or None,
        golden_dir=Path(os.environ.get("KUNDALI_GOLDEN_DIR", str(ROOT / "tests" / "golden"))),
    )
