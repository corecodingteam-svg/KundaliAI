"""Field-level encryption (AES-256-GCM) for personal data columns.

Encrypted: names, birth date/time, place names, event notes, feedback
comments, device tokens. Ciphertext layout::

    0x01 | key_id (1 byte) | nonce (12 bytes) | ciphertext + 16-byte tag

The column name is bound as associated data, so a value copied into another
column fails to decrypt. The key comes from ``KUNDALI_FIELD_ENCRYPTION_KEY``
(base64, 32 bytes) now and from AWS KMS in Stage 9. Plaintext and keys are
never logged or included in reprs or error messages.
"""

from __future__ import annotations

import base64
import hashlib
import logging
import os
from functools import lru_cache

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
    """AES-256-GCM encrypt/decrypt bound to a column context."""

    def __init__(self, key: bytes, key_id: int = 1) -> None:
        if len(key) != 32:
            raise ValueError("field encryption key must be 32 bytes (AES-256)")
        if not 0 <= key_id <= 255:
            raise ValueError("key_id must fit in one byte")
        self._aead = AESGCM(key)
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
        if blob[1] != self.key_id:
            raise DecryptionError(f"ciphertext uses key id {blob[1]}, cipher has {self.key_id}")
        nonce, ct = blob[2 : 2 + NONCE_BYTES], blob[2 + NONCE_BYTES :]
        try:
            return self._aead.decrypt(nonce, ct, context.encode("utf-8")).decode("utf-8")
        except InvalidTag as exc:
            raise DecryptionError("authentication failed (wrong key or column)") from exc


def generate_key() -> str:
    """A new random key, base64-encoded (for .env / secrets manager)."""
    return base64.b64encode(os.urandom(32)).decode("ascii")


@lru_cache(maxsize=1)
def get_cipher() -> FieldCipher:
    """Process-wide cipher from settings. In dev/test without a configured key,
    a fixed development key is used (with a warning); elsewhere it is an error."""
    s = get_settings()
    if s.field_encryption_key:
        return FieldCipher(base64.b64decode(s.field_encryption_key), s.field_encryption_key_id)
    if s.env in ("dev", "test"):
        logger.warning("KUNDALI_FIELD_ENCRYPTION_KEY not set: using the development key")
        return FieldCipher(_DEV_KEY, 0)
    raise RuntimeError("KUNDALI_FIELD_ENCRYPTION_KEY is required outside dev/test")
