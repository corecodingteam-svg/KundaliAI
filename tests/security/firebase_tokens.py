"""Mock Firebase ID tokens for tests: real RS256 JWTs signed with a test key,
verified by the real firebase-admin code path. Only the download of
Google's public certificates is replaced (by our test certificate)."""

from __future__ import annotations

import datetime as dt
import time
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

import jwt
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

PROJECT = "kundalipro"
KID = "test-key-1"


def _keypair() -> tuple[Any, bytes]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "securetoken.test")])
    now = dt.datetime.now(dt.UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - dt.timedelta(days=1))
        .not_valid_after(now + dt.timedelta(days=30))
        .sign(key, hashes.SHA256())
    )
    return key, cert.public_bytes(serialization.Encoding.PEM)


_KEY, _CERT = _keypair()
_OTHER_KEY, _ = _keypair()  # signs "forged" tokens


@dataclass
class Tokens:
    """Builds ID tokens; ``certs_down`` simulates Google's key endpoint failing."""

    certs_down: bool = False

    def make(
        self,
        uid: str = "user-a",
        *,
        role: str | None = None,
        project: str = PROJECT,
        issuer: str | None = None,
        expires_in: int = 3600,
        issued_ago: int = 10,
        forged: bool = False,
        kid: str = KID,
        extra: dict[str, Any] | None = None,
    ) -> str:
        now = int(time.time())
        claims: dict[str, Any] = {
            "iss": issuer or f"https://securetoken.google.com/{project}",
            "aud": project,
            "auth_time": now - issued_ago,
            "user_id": uid,
            "sub": uid,
            "iat": now - issued_ago,
            "exp": now - issued_ago + expires_in,
            "firebase": {"identities": {}, "sign_in_provider": "password"},
            **(extra or {}),
        }
        if role is not None:
            claims["role"] = role
        key = _OTHER_KEY if forged else _KEY
        return jwt.encode(claims, key, algorithm="RS256", headers={"kid": kid})

    def bearer(self, uid: str = "user-a", **kw: Any) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.make(uid, **kw)}"}


@pytest.fixture
def firebase(monkeypatch: pytest.MonkeyPatch) -> Iterator[Tokens]:
    """Real verification against our test certificate (project kundalipro)."""
    from google.auth import exceptions
    from google.oauth2 import id_token

    from api.auth import reset_firebase_app

    tokens = Tokens()

    def fetch(request: Any, url: str) -> dict[str, str]:
        if tokens.certs_down:
            raise exceptions.TransportError("certificate endpoint unreachable")
        return {KID: _CERT.decode()}

    monkeypatch.setattr(id_token, "_fetch_certs", fetch)
    reset_firebase_app()
    yield tokens
    reset_firebase_app()
