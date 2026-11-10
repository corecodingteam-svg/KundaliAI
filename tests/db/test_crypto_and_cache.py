"""Field encryption and the encrypted Redis chart cache (no database needed)."""

import base64
import os

import pytest

from db.cache import ChartCache, chart_cache_key
from db.crypto import DecryptionError, FieldCipher, generate_key, get_cipher
from engine.models import ChartSettings
from tests.rules.helpers import BASE


def test_round_trip_unicode() -> None:
    c = FieldCipher(os.urandom(32))
    for text in ("Asha Verma", "आशा वर्मा", "1990-05-15", ""):
        assert c.decrypt(c.encrypt(text, "t.c"), "t.c") == text


def test_ciphertext_is_random_and_not_plaintext() -> None:
    c = FieldCipher(os.urandom(32))
    a, b = c.encrypt("Asha Verma", "t.c"), c.encrypt("Asha Verma", "t.c")
    assert a != b  # fresh nonce each time
    assert b"Asha" not in a and "आशा".encode() not in c.encrypt("आशा", "t.c")


def test_column_binding_and_tamper_and_wrong_key() -> None:
    c = FieldCipher(os.urandom(32))
    blob = c.encrypt("secret", "birth_profiles.name")
    with pytest.raises(DecryptionError):
        c.decrypt(blob, "birth_profiles.place_name")  # copied to another column
    tampered = blob[:-1] + bytes([blob[-1] ^ 1])
    with pytest.raises(DecryptionError):
        c.decrypt(tampered, "birth_profiles.name")
    with pytest.raises(DecryptionError):
        FieldCipher(os.urandom(32)).decrypt(blob, "birth_profiles.name")
    with pytest.raises(DecryptionError, match="key id"):
        FieldCipher(os.urandom(32), key_id=2).decrypt(blob, "birth_profiles.name")


def test_key_never_in_repr_and_validation() -> None:
    key = os.urandom(32)
    c = FieldCipher(key)
    assert key.hex() not in repr(c) and "hidden" in repr(c)
    with pytest.raises(ValueError, match="32 bytes"):
        FieldCipher(b"short")
    assert len(base64.b64decode(generate_key())) == 32


def test_dev_cipher_available_in_dev() -> None:
    assert get_cipher().decrypt(get_cipher().encrypt("x", "c"), "c") == "x"


class DictStore:
    """Minimal Redis stand-in."""

    def __init__(self) -> None:
        self.data: dict[str, bytes] = {}
        self.ttl: dict[str, int | None] = {}

    def get(self, key: str) -> bytes | None:
        return self.data.get(key)

    def set(self, key: str, value: bytes, ex: int | None = None) -> bool:
        self.data[key], self.ttl[key] = value, ex
        return True


def test_chart_cache_round_trip_encrypted_and_keyed_by_hash() -> None:
    store = DictStore()
    cache = ChartCache(store, ttl_seconds=60)
    assert cache.get(BASE.birth, BASE.settings) is None
    cache.put(BASE)
    (key,) = store.data
    assert key == chart_cache_key(BASE.birth, BASE.settings) and key.startswith("chart:v1:")
    assert "1990" not in key and b"1990-05-15" not in store.data[key]  # nothing readable
    assert store.ttl[key] == 60
    assert cache.get(BASE.birth, BASE.settings) == BASE
    other = ChartSettings(ayanamsa="raman")
    assert chart_cache_key(BASE.birth, other) != key
    assert chart_cache_key(BASE.birth, BASE.settings, "9.9.9") != key
