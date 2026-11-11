"""Tester login for the console (PBKDF2-SHA256 password hashes, stdlib only).

Local development only since Stage 8: staging signs testers in with Firebase
(tools/console/firebase_auth.py and the tester/admin claim).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 240_000


def hash_password(password: str, *, salt: bytes | None = None, iterations: int = ITERATIONS) -> str:
    """Encoded hash: pbkdf2_sha256$<iterations>$<salt b64>$<hash b64>."""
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


def verify_password(password: str, encoded: str) -> bool:
    """Constant-time check of a password against an encoded hash."""
    try:
        algorithm, iterations, salt_b64, hash_b64 = encoded.split("$")
        if algorithm != ALGORITHM:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), base64.b64decode(salt_b64), int(iterations)
        )
        return hmac.compare_digest(digest, base64.b64decode(hash_b64))
    except (ValueError, TypeError):
        return False


def authenticate(users: dict[str, str], name: str, password: str) -> bool:
    """True if ``name`` exists and ``password`` matches. Always does one hash
    computation so timing does not reveal which usernames exist."""
    encoded = users.get(name.strip())
    if encoded is None:
        verify_password(password, hash_password("not-a-user", salt=b"0" * 16))
        return False
    return verify_password(password, encoded)
