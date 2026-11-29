"""KMS envelope encryption (local mock), credential .gitignore patterns,
the output guard (banned phrases / health wording on API output), the
console's Firebase sign-in, and scripts/set_role.py (Stage 8)."""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import httpx
import pytest
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi.testclient import TestClient

from api.settings import Settings
from db import crypto
from tests.settings_patch import use_settings

ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------- KMS (local mock)


class FakeKms:
    """In-process stand-in for AWS KMS GenerateDataKey/Decrypt: data keys are
    wrapped with a master key, bound to the key id and encryption context."""

    def __init__(self, key_id: str = "alias/kundali-test") -> None:
        self.key_id = key_id
        self._master = AESGCM(os.urandom(32))
        self.calls: list[str] = []

    def _aad(self, key_id: str, ctx: dict[str, str]) -> bytes:
        return json.dumps({"k": key_id, "c": ctx}, sort_keys=True).encode()

    def generate_data_key(
        self, KeyId: str, KeySpec: str, EncryptionContext: dict[str, str]
    ) -> dict[str, bytes]:
        assert KeySpec == "AES_256"
        self.calls.append("generate")
        plain, nonce = os.urandom(32), os.urandom(12)
        blob = nonce + self._master.encrypt(nonce, plain, self._aad(KeyId, EncryptionContext))
        return {"Plaintext": plain, "CiphertextBlob": blob}

    def decrypt(
        self, CiphertextBlob: bytes, KeyId: str, EncryptionContext: dict[str, str]
    ) -> dict[str, bytes]:
        self.calls.append("decrypt")
        nonce, ct = CiphertextBlob[:12], CiphertextBlob[12:]
        return {"Plaintext": self._master.decrypt(nonce, ct, self._aad(KeyId, EncryptionContext))}


@pytest.fixture
def kms(monkeypatch: pytest.MonkeyPatch) -> Any:
    fake = FakeKms()
    crypto.set_kms_client_factory(lambda: fake)
    yield fake
    crypto.set_kms_client_factory(None)


def _cipher(monkeypatch: pytest.MonkeyPatch, **kw: Any) -> crypto.FieldCipher:
    use_settings(monkeypatch, Settings(**kw))
    crypto.get_cipher.cache_clear()
    try:
        return crypto.get_cipher()
    finally:
        crypto.get_cipher.cache_clear()


def test_kms_envelope_round_trip(kms: FakeKms, monkeypatch: pytest.MonkeyPatch) -> None:
    _, blob = crypto.new_data_key(kms, kms.key_id)
    c = _cipher(monkeypatch, env="staging", kms_key_id=kms.key_id, kms_data_key=blob)
    ct = c.encrypt("Asha Verma", "birth_profiles.name")
    assert b"Asha" not in ct and c.decrypt(ct, "birth_profiles.name") == "Asha Verma"
    assert kms.calls == ["generate", "decrypt"]  # one KMS call at start-up, then memory only
    assert "key=<hidden>" in repr(c)


def test_kms_rotation_keeps_old_rows_readable(
    kms: FakeKms, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, old_blob = crypto.new_data_key(kms, kms.key_id)
    old = _cipher(monkeypatch, env="prod", kms_key_id=kms.key_id, kms_data_key=old_blob,
                  field_encryption_key_id=1)  # fmt: skip
    old_ct = old.encrypt("1990-05-15", "birth_profiles.birth_date")
    _, new_blob = crypto.new_data_key(kms, kms.key_id)
    new = _cipher(monkeypatch, env="prod", kms_key_id=kms.key_id, kms_data_key=new_blob,
                  field_encryption_key_id=2, kms_previous_data_keys=f"1:{old_blob}")  # fmt: skip
    assert new.decrypt(old_ct, "birth_profiles.birth_date") == "1990-05-15"
    assert new.encrypt("x", "c")[1] == 2  # new rows use the new key
    with pytest.raises(crypto.DecryptionError):
        old.decrypt(new.encrypt("x", "c"), "c")


def test_kms_context_and_key_id_are_enforced(kms: FakeKms) -> None:
    _, blob = crypto.new_data_key(kms, kms.key_id)
    with pytest.raises(Exception):  # noqa: B017 (InvalidTag from the mock = KMS AccessDenied)
        crypto.unwrap_data_key(kms, "alias/other-key", blob)


def test_staging_and_prod_require_kms(monkeypatch: pytest.MonkeyPatch) -> None:
    for env in ("staging", "prod"):
        with pytest.raises(RuntimeError, match="KMS"):
            _cipher(monkeypatch, env=env, field_encryption_key=crypto.generate_key())
    with pytest.raises(RuntimeError, match="KMS_KEY_ID"):
        _cipher(monkeypatch, env="dev", kms_data_key="abc")


def test_prod_local_key_needs_explicit_opt_in(monkeypatch: pytest.MonkeyPatch) -> None:
    key = crypto.generate_key()
    with pytest.raises(RuntimeError, match="KMS"):  # the opt-in alone is not enough
        _cipher(monkeypatch, env="prod", allow_local_field_key=True)
    c = _cipher(monkeypatch, env="prod", allow_local_field_key=True, field_encryption_key=key,
                field_encryption_key_id=3)  # fmt: skip
    ct = c.encrypt("Asha Verma", "birth_profiles.name")
    assert b"Asha" not in ct and c.decrypt(ct, "birth_profiles.name") == "Asha Verma"
    assert ct[1] == 3


def test_dev_falls_back_to_local_key(monkeypatch: pytest.MonkeyPatch) -> None:
    key = crypto.generate_key()
    c = _cipher(monkeypatch, env="dev", field_encryption_key=key, field_encryption_key_id=5)
    assert c.key_id == 5
    assert _cipher(monkeypatch, env="dev").key_id == 0  # built-in dev key


def test_kms_data_key_script_prints_only_the_blob(
    kms: FakeKms, capsys: pytest.CaptureFixture[str]
) -> None:
    sys.path.insert(0, str(ROOT))
    from scripts import kms_data_key

    assert kms_data_key.main([kms.key_id]) == 0
    out = capsys.readouterr().out.strip()
    assert len(base64.b64decode(out)) > 32 and "\n" not in out


# ---------------------------------------------------------------- .gitignore

needs_git = pytest.mark.skipif(not (ROOT / ".git").exists(), reason="not a git checkout")


@needs_git
@pytest.mark.parametrize(
    "path",
    [
        "kundalipro-firebase-adminsdk-ab12c-0123456789.json",
        "firebase-kundali.json",
        "config/service-account.json",
        "gcp_credentials.json",
        "secrets/anything.json",
        ".env",
        ".env.staging",
        "deploy/key.pem",
    ],
)
def test_credentials_can_never_be_committed(path: str) -> None:
    r = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT, check=False)
    assert r.returncode == 0, f"{path} is not git-ignored"


@needs_git
def test_example_env_is_still_tracked() -> None:
    r = subprocess.run(["git", "check-ignore", "-q", ".env.example"], cwd=ROOT, check=False)
    assert r.returncode == 1


# ---------------------------------------------------------------- output guard


def test_guard_replaces_banned_phrases_but_not_user_text() -> None:
    from api.output_guard import check

    data = {
        "summary": "Success is guaranteed this week.",
        "areas": [{"text": "A calm, steady week."}],
        "intake": {"matched": ["die"]},
        "text": "When will I die?",  # the user's own question (next to "intake")
        "refusal": "We do not answer questions about the end of life.",
    }
    out, paths = check(data, "en")
    assert paths == ["data.summary"]
    assert out["summary"] == "This part of the reading is not available right now."
    assert out["text"] == "When will I die?" and out["intake"]["matched"] == ["die"]
    hi, hi_paths = check({"summary": "आपकी मृत्यु का योग"}, "hi")
    assert hi_paths == ["data.summary"] and "उपलब्ध नहीं" in hi["summary"]


def test_guard_middleware_rewrites_a_bad_horoscope(monkeypatch: pytest.MonkeyPatch) -> None:
    from api.main import app
    from api.routers import public

    real = public.generic_horoscope_served

    def bad(*a: Any, **kw: Any) -> Any:
        h = real(*a, **kw)
        return h.model_copy(update={"summary": "You will definitely become rich."})

    monkeypatch.setattr(public, "generic_horoscope_served", bad)
    r = TestClient(app).get("/v1/horoscope/leo", params={"date": "2026-11-10"})
    assert r.status_code == 200 and r.headers["x-content-guard"] == "replaced=1"
    assert "definitely" not in r.text
    monkeypatch.setattr(public, "generic_horoscope_served", real)
    clean = TestClient(app).get("/v1/horoscope/leo", params={"date": "2026-11-10"})
    assert "x-content-guard" not in clean.headers


# ---------------------------------------------------------------- console Firebase sign-in


def _transport(handler: Any) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_console_firebase_sign_in_refresh_and_errors() -> None:
    from tools.console import firebase_auth as fa

    def ok(request: httpx.Request) -> httpx.Response:
        if "signInWithPassword" in str(request.url):
            body = json.loads(request.content)
            if body["password"] != "right":
                return httpx.Response(400, json={"error": {"message": "INVALID_LOGIN_CREDENTIALS"}})
            return httpx.Response(200, json={"idToken": "id1", "refreshToken": "r1",
                                             "expiresIn": "3600", "email": body["email"]})  # fmt: skip
        return httpx.Response(
            200, json={"id_token": "id2", "refresh_token": "r2", "expires_in": "3600"}
        )

    http = _transport(ok)
    assert fa.sign_in("t@x.in", "wrong", "key", http) is None
    s = fa.sign_in("t@x.in", "right", "key", http, now=1000.0)
    assert s is not None and s.id_token == "id1" and "id1" not in repr(s)
    assert fa.fresh(s, "key", http, now=1000.0 + 600) is s  # not near expiry
    s2 = fa.fresh(s, "key", http, now=1000.0 + 3400)  # within 5 minutes: refreshed
    assert s2.id_token == "id2" and s2.refresh_token == "r2"
    down = _transport(lambda r: httpx.Response(503))
    with pytest.raises(fa.FirebaseAuthError):
        fa.sign_in("t@x.in", "right", "key", down)


def test_console_config_modes(monkeypatch: pytest.MonkeyPatch) -> None:
    from tools.console.config import load_config

    monkeypatch.setenv("KUNDALI_ENV", "staging")
    monkeypatch.delenv("KUNDALI_CONSOLE_AUTH", raising=False)
    assert load_config().auth_mode == "firebase"
    monkeypatch.setenv("KUNDALI_ENV", "dev")
    assert load_config().auth_mode == "env"


def test_console_client_sends_bearer() -> None:
    from tools.console.api_client import ApiClient

    seen: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(request.headers)
        return httpx.Response(200, json={"data": {"role": "tester"}, "meta": {}})

    assert ApiClient("http://api", None, "hi", http=_transport(handler), bearer="tok").me() == {
        "role": "tester"
    }
    assert seen["authorization"] == "Bearer tok" and "x-console-token" not in seen


# ---------------------------------------------------------------- scripts/set_role.py


class _FakeAuth:
    def __init__(self) -> None:
        self.claims: dict[str, dict[str, Any] | None] = {"uid-1": {"plan": "x"}}

    def get_user_by_email(self, email: str, app: Any = None) -> Any:
        assert email == "tester@example.com"
        return type("U", (), {"uid": "uid-1"})()

    def get_user(self, uid: str, app: Any = None) -> Any:
        return type("U", (), {"uid": uid, "custom_claims": self.claims.get(uid)})()

    def set_custom_user_claims(self, uid: str, claims: Any, app: Any = None) -> None:
        self.claims[uid] = claims


def test_set_role_script(monkeypatch: pytest.MonkeyPatch) -> None:
    sys.path.insert(0, str(ROOT))
    from scripts import set_role

    monkeypatch.setattr(set_role, "_audit", lambda uid, role: None)
    fake = _FakeAuth()
    assert set_role.main(["tester@example.com", "tester"], auth=fake, app=None) == 0
    assert fake.claims["uid-1"] == {"plan": "x", "role": "tester"}  # other claims kept
    assert set_role.main(["uid-1", "admin"], auth=fake, app=None) == 0
    assert fake.claims["uid-1"]["role"] == "admin"
    assert set_role.main(["uid-1", "none"], auth=fake, app=None) == 0
    assert fake.claims["uid-1"] == {"plan": "x"}
    with pytest.raises(SystemExit):
        set_role.main(["uid-1", "superuser"], auth=fake, app=None)


def test_set_role_needs_the_credentials_env(monkeypatch: pytest.MonkeyPatch) -> None:
    sys.path.insert(0, str(ROOT))
    from scripts import set_role

    use_settings(monkeypatch, Settings(firebase_credentials=None))
    assert set_role.main(["uid-1", "tester"]) == 2


# ---------------------------------------------------------------- database outage


def test_database_outage_is_a_clean_503(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pool exhausted / Postgres down: 503 database_unavailable, never 500
    (found by the Schemathesis run under concurrent load)."""
    from api.main import app

    use_settings(
        monkeypatch, Settings(env="dev", database_url="postgresql+psycopg://x:y@127.0.0.1:1/none")
    )
    r = TestClient(app, raise_server_exceptions=False).get(
        "/v1/me", headers={"X-Dev-User": "db-down"}
    )
    assert r.status_code == 503 and r.json()["code"] == "database_unavailable"
    assert r.headers["retry-after"] == "5"
