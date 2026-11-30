"""Own email + password accounts: password hashing, the email lookup index and signed tokens.

* **Passwords**: PBKDF2-HMAC-SHA256, 600 000 iterations, 16-byte random salt
  (``pbkdf2_sha256$<iterations>$<salt b64>$<hash b64>``); only the hash is stored.
* **Emails**: normalised (trimmed, lower-case), stored encrypted (``users.email``) and
  found through ``email_index`` = HMAC-SHA256(``KUNDALI_EMAIL_INDEX_KEY``, email), so the
  database never holds a readable email address.
* **Tokens**: HS256 JWTs signed with ``KUNDALI_AUTH_SECRET``. An access token (15 min) carries
  the uid (``sub``) and role; a refresh token (30 days) carries the uid and the account's
  ``token_version``. Logging out or changing the password bumps the version, which voids every
  refresh token; access tokens simply run out.

Outside dev/test both keys are required: start-up of the auth code fails without them.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import logging
import os
import re
import secrets
import time
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Literal

import jwt

from api.settings import get_settings

logger = logging.getLogger(__name__)

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000
ISSUER = "kundali"
JWT_ALG = "HS256"
LEEWAY_SECONDS = 10
PASSWORD_MAX = 256
EMAIL_MAX = 254
# A pragmatic check (one @, a dot in the domain, no spaces); the real proof is the user signing in.
_EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]+\.[^@\s]{2,}$")
_DEV_ENVS = ("dev", "test")
_DEV_AUTH_SECRET = b"kundali-dev-auth-secret-not-for-production-use!!"
_DEV_INDEX_KEY = b"kundali-dev-email-index-key-not-for-production!!"

TokenType = Literal["access", "refresh"]


class AuthConfigError(RuntimeError):
    """A required auth key is missing outside dev/test."""


class InvalidTokenError(Exception):
    """The token is malformed, forged, of the wrong type or expired."""

    def __init__(self, code: str = "invalid_token") -> None:
        super().__init__(code)
        self.code = code


# ---------------------------------------------------------------- keys


def _decode_key(raw: str) -> bytes:
    """A configured key: base64 or hex if it decodes to 32+ bytes, else its UTF-8 bytes."""
    for decode in (base64.b64decode, bytes.fromhex):
        try:
            out = decode(raw)
        except ValueError:
            continue
        if len(out) >= 32:
            return out
    return raw.encode("utf-8")


def _key(value: str | None, dev_default: bytes, name: str) -> bytes:
    if value:
        key = _decode_key(value)
        if len(key) < 32:
            raise AuthConfigError(f"{name} must be at least 32 bytes")
        return key
    if get_settings().env in _DEV_ENVS:
        return dev_default
    raise AuthConfigError(f"{name} is required outside dev/test (openssl rand -base64 32)")


@lru_cache(maxsize=1)
def auth_secret() -> bytes:
    return _key(get_settings().auth_secret, _DEV_AUTH_SECRET, "KUNDALI_AUTH_SECRET")


@lru_cache(maxsize=1)
def email_index_key() -> bytes:
    return _key(get_settings().email_index_key, _DEV_INDEX_KEY, "KUNDALI_EMAIL_INDEX_KEY")


def reset_keys() -> None:
    """Forget the cached keys (tests and settings changes)."""
    auth_secret.cache_clear()
    email_index_key.cache_clear()


# ---------------------------------------------------------------- passwords


def hash_password(password: str, *, salt: bytes | None = None, iterations: int = ITERATIONS) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return "$".join(
        (
            ALGORITHM,
            str(iterations),
            base64.b64encode(salt).decode(),
            base64.b64encode(digest).decode(),
        )
    )


@lru_cache(maxsize=1)
def _dummy_hash() -> str:
    return hash_password("not-a-real-password", salt=b"\0" * 16)


def verify_password(password: str, encoded: str | None) -> bool:
    """Constant-time check. With no stored hash it still does one full hash computation, so the
    response time does not reveal which emails have accounts."""
    target = encoded or _dummy_hash()
    try:
        algorithm, iterations, salt_b64, hash_b64 = target.split("$")
        if algorithm != ALGORITHM:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), base64.b64decode(salt_b64), int(iterations)
        )
        ok = hmac.compare_digest(digest, base64.b64decode(hash_b64))
    except (ValueError, TypeError):
        return False
    return ok and encoded is not None


def needs_rehash(encoded: str) -> bool:
    """True when the hash uses fewer iterations than today's setting."""
    parts = encoded.split("$")
    return len(parts) != 4 or parts[0] != ALGORITHM or int(parts[1]) < ITERATIONS


def password_problem(password: str) -> str | None:
    """None if acceptable, else an error code."""
    if len(password) < get_settings().password_min_length:
        return "password_too_short"
    if len(password) > PASSWORD_MAX:
        return "password_too_long"
    return None


# ---------------------------------------------------------------- emails


def normalise_email(email: str) -> str | None:
    """Trimmed lower-case email, or None if it does not look like one."""
    e = email.strip().lower()
    return e if len(e) <= EMAIL_MAX and _EMAIL_RE.match(e) else None


def email_index(normalised: str) -> str:
    return hmac.new(email_index_key(), normalised.encode("utf-8"), hashlib.sha256).hexdigest()


def new_uid() -> str:
    """A random account uid (never one of the internal prefixes)."""
    return "u_" + secrets.token_hex(16)


# ---------------------------------------------------------------- tokens


@dataclass(frozen=True)
class TokenPair:
    access_token: str
    refresh_token: str
    expires_in: int  # access token lifetime, seconds

    def __repr__(self) -> str:
        return f"TokenPair(expires_in={self.expires_in}, tokens=<hidden>)"


def _encode(claims: dict[str, Any]) -> str:
    return jwt.encode(claims, auth_secret(), algorithm=JWT_ALG)


def issue_tokens(uid: str, role: str, version: int, now: float | None = None) -> TokenPair:
    s = get_settings()
    t = int(time.time() if now is None else now)
    access_ttl = s.access_token_minutes * 60
    access = _encode(
        {"iss": ISSUER, "typ": "access", "sub": uid, "role": role, "iat": t, "exp": t + access_ttl}
    )
    refresh = _encode(
        {
            "iss": ISSUER, "typ": "refresh", "sub": uid, "ver": version, "iat": t,
            "exp": t + s.refresh_token_days * 86400, "jti": secrets.token_urlsafe(12),
        }
    )  # fmt: skip
    return TokenPair(access_token=access, refresh_token=refresh, expires_in=access_ttl)


def verify_token(token: str, expected: TokenType) -> dict[str, Any]:
    """Verified claims of one of our tokens, or InvalidTokenError (never echoing library messages)."""
    try:
        claims: dict[str, Any] = jwt.decode(
            token,
            auth_secret(),
            algorithms=[JWT_ALG],
            issuer=ISSUER,
            leeway=LEEWAY_SECONDS,
            options={"require": ["exp", "iat", "sub", "typ", "iss"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise InvalidTokenError("token_expired") from exc
    except jwt.PyJWTError as exc:
        raise InvalidTokenError() from exc
    sub = claims.get("sub")
    if claims.get("typ") != expected or not isinstance(sub, str) or not sub.startswith("u_"):
        raise InvalidTokenError()
    return claims
