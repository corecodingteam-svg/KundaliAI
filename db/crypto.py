"""Field-level encryption (AES-256-GCM) for personal data columns.

Encrypted: names, birth date/time, place names, event notes, feedback
comments, device tokens. Ciphertext layout::

    0x01 | key_id (1 byte) | nonce (12 bytes) | ciphertext + 16-byte tag

The column name is bound as associated data, so a value copied into another
column fails to decrypt. Plaintext and keys are never logged or included in
reprs or error messages.

Keys (Stage 8):

* **staging / prod: AWS KMS envelope encryption.** A 256-bit data key is
  generated once by KMS (``scripts/kms_data_key.py``); only its encrypted
  form (``KUNDALI_KMS_DATA_KEY``, base64 CiphertextBlob) is stored, in
  Secrets Manager. At start-up the process asks KMS to decrypt it (key
  ``KUNDALI_KMS_KEY_ID``, fixed encryption context) and keeps the plaintext
  in memory only. Rotation: generate a new data key with a new key id; old
  ones stay readable via ``KUNDALI_KMS_PREVIOUS_DATA_KEYS``.
* **dev / test:** ``KUNDALI_FIELD_ENCRYPTION_KEY`` (base64, 32 bytes) or the
  built-in development key. A local KMS mock can be used through
  ``KUNDALI_KMS_ENDPOINT_URL`` (tests use an in-process fake).
"""

from __future__ import annotations

import base64
import hashlib
import logging
import os
from collections.abc import Callable
from functools import lru_cache
from typing import Any

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from api.settings import get_settings

FORMAT_VERSION = 1
NONCE_BYTES = 12
_DEV_KEY = hashlib.sha256(b"kundali-engine-dev-only-field-key-NOT-FOR-PRODUCTION").digest()

logger = logging.getLogger(__name__)


class DecryptionError(ValueError):
    """Ciphertext is corrupt, from another column, or encrypted with another key."""


class FieldCipher:
    """AES-256-GCM encrypt/decrypt bound to a column context. Encrypts with
    the current key; decrypts with it or any ``previous`` key (rotation)."""

    def __init__(
        self, key: bytes, key_id: int = 1, previous: dict[int, bytes] | None = None
    ) -> None:
        for k_id, k in {key_id: key, **(previous or {})}.items():
            if len(k) != 32:
                raise ValueError("field encryption key must be 32 bytes (AES-256)")
            if not 0 <= k_id <= 255:
                raise ValueError("key_id must fit in one byte")
        self._aead = AESGCM(key)
        self._old = {k_id: AESGCM(k) for k_id, k in (previous or {}).items() if k_id != key_id}
        self.key_id = key_id

    def __repr__(self) -> str:
        return f"FieldCipher(key_id={self.key_id}, key=<hidden>)"

    def encrypt(self, plaintext: str, context: str) -> bytes:
        """Encrypt text for the given column context (e.g. 'birth_profiles.name')."""
        nonce = os.urandom(NONCE_BYTES)
        ct = self._aead.encrypt(nonce, plaintext.encode("utf-8"), context.encode("utf-8"))
        return bytes([FORMAT_VERSION, self.key_id]) + nonce + ct

    def decrypt(self, blob: bytes, context: str) -> str:
        """Decrypt a value written by :meth:`encrypt` for the same context."""
        if len(blob) < 2 + NONCE_BYTES + 16 or blob[0] != FORMAT_VERSION:
            raise DecryptionError("unrecognised ciphertext format")
        aead = self._aead if blob[1] == self.key_id else self._old.get(blob[1])
        if aead is None:
            raise DecryptionError(f"ciphertext uses key id {blob[1]}, cipher has {self.key_id}")
        nonce, ct = blob[2 : 2 + NONCE_BYTES], blob[2 + NONCE_BYTES :]
        try:
            return aead.decrypt(nonce, ct, context.encode("utf-8")).decode("utf-8")
        except InvalidTag as exc:
            raise DecryptionError("authentication failed (wrong key or column)") from exc


def generate_key() -> str:
    """A new random key, base64-encoded (for .env / secrets manager)."""
    return base64.b64encode(os.urandom(32)).decode("ascii")


# ---------------------------------------------------------------- AWS KMS

KMS_CONTEXT = {"service": "kundali-engine", "purpose": "field-encryption"}
_kms_factory: Callable[[], Any] | None = None


def set_kms_client_factory(factory: Callable[[], Any] | None) -> None:
    """Use another KMS client (tests: a local mock). Resets the cipher."""
    global _kms_factory  # noqa: PLW0603
    _kms_factory = factory
    get_cipher.cache_clear()


def kms_client() -> Any:
    """boto3 KMS client for the configured region (or the injected mock)."""
    if _kms_factory is not None:
        return _kms_factory()
    import boto3

    s = get_settings()
    return boto3.client("kms", region_name=s.kms_region, endpoint_url=s.kms_endpoint_url)


def new_data_key(client: Any, key_id: str) -> tuple[bytes, str]:
    """(plaintext data key, base64 CiphertextBlob) from KMS GenerateDataKey."""
    resp = client.generate_data_key(KeyId=key_id, KeySpec="AES_256", EncryptionContext=KMS_CONTEXT)
    return bytes(resp["Plaintext"]), base64.b64encode(resp["CiphertextBlob"]).decode("ascii")


def unwrap_data_key(client: Any, key_id: str, blob_b64: str) -> bytes:
    """Decrypt a stored data key with KMS (the plaintext never leaves memory)."""
    resp = client.decrypt(
        CiphertextBlob=base64.b64decode(blob_b64), KeyId=key_id, EncryptionContext=KMS_CONTEXT
    )
    key = bytes(resp["Plaintext"])
    if len(key) != 32:
        raise ValueError("KMS data key must be 32 bytes (AES-256)")
    return key


def _previous_keys(raw: str | None) -> dict[int, str]:
    out: dict[int, str] = {}
    for entry in (raw or "").split(";"):
        if entry.strip():
            k_id, _, blob = entry.strip().partition(":")
            out[int(k_id)] = blob
    return out


@lru_cache(maxsize=1)
def get_cipher() -> FieldCipher:
    """Process-wide cipher. staging/prod: KMS envelope keys, or the local key when
    ``allow_local_field_key`` is set (self-hosted, no AWS). dev/test: KMS when configured, else the
    local key, else the dev key."""
    s = get_settings()
    if s.kms_data_key:
        if not s.kms_key_id:
            raise RuntimeError("KUNDALI_KMS_KEY_ID is required with KUNDALI_KMS_DATA_KEY")
        client = kms_client()
        current = unwrap_data_key(client, s.kms_key_id, s.kms_data_key)
        previous = {
            k_id: unwrap_data_key(client, s.kms_key_id, blob)
            for k_id, blob in _previous_keys(s.kms_previous_data_keys).items()
        }
        return FieldCipher(current, s.field_encryption_key_id, previous)
    if s.env not in ("dev", "test"):
        if s.allow_local_field_key and s.field_encryption_key:
            return FieldCipher(base64.b64decode(s.field_encryption_key), s.field_encryption_key_id)
        raise RuntimeError(
            "staging/prod need AWS KMS envelope encryption: set KUNDALI_KMS_KEY_ID and "
            "KUNDALI_KMS_DATA_KEY (scripts/kms_data_key.py), or on a self-hosted server "
            "KUNDALI_ALLOW_LOCAL_FIELD_KEY=true with KUNDALI_FIELD_ENCRYPTION_KEY"
        )
    if s.field_encryption_key:
        return FieldCipher(base64.b64decode(s.field_encryption_key), s.field_encryption_key_id)
    logger.warning("KUNDALI_FIELD_ENCRYPTION_KEY not set: using the development key")
    return FieldCipher(_DEV_KEY, 0)
