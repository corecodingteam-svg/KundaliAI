"""Runtime configuration, read from environment variables (12-factor).

Shared by the API and the Celery workers. Defaults suit local docker-compose;
production values come from the server's environment (deploy/.env on the VPS).
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings. Env vars are prefixed with ``KUNDALI_``."""

    model_config = SettingsConfigDict(env_prefix="KUNDALI_", env_file=".env", extra="ignore")

    env: str = Field(default="dev", description="dev | staging | prod")
    database_url: str = "postgresql+psycopg://kundali:kundali@localhost:5432/kundali"
    redis_url: str = "redis://localhost:6379/0"
    mlflow_tracking_uri: str = "http://localhost:5000"
    data_dir: str = "data"
    log_level: str = "INFO"
    # Connection pool per process (2 uvicorn workers x this <= Postgres max_connections).
    db_pool_size: int = 10
    db_max_overflow: int = 10
    db_pool_timeout: float = 10.0

    # ---- field encryption (AES-256-GCM; db.crypto) ----
    # staging/prod: AWS KMS envelope encryption. ``kms_data_key`` is the
    # base64 CiphertextBlob of a 256-bit data key from KMS GenerateDataKey
    # (scripts/kms_data_key.py); it is decrypted once at start-up with
    # ``kms_key_id``. dev/test: a local base64 key, else the built-in dev key.
    field_encryption_key: str | None = None
    field_encryption_key_id: int = 1
    # Self-hosted staging/prod without AWS: an explicit opt-in to use ``field_encryption_key`` (32 bytes,
    # base64) instead of KMS. Off by default, so a missing KMS configuration still stops start-up.
    allow_local_field_key: bool = False
    kms_key_id: str | None = None
    kms_data_key: str | None = None
    # Older data keys still needed to read existing rows after a rotation:
    # "<key_id>:<base64 CiphertextBlob>" entries separated by ";".
    kms_previous_data_keys: str | None = None
    kms_region: str = "ap-south-1"
    kms_endpoint_url: str | None = None  # local KMS mock only
    chart_cache_ttl_seconds: int = 30 * 24 * 3600

    # ---- auth (own email + password accounts; api.accounts) ----
    # HMAC-SHA256 key that signs access and refresh tokens (32+ random bytes, base64 or hex).
    # Required outside dev/test; changing it signs everyone out.
    auth_secret: str | None = None
    # HMAC key for the email lookup index: emails are stored encrypted, found by this keyed hash.
    # Required outside dev/test; changing it makes existing accounts unfindable, so never rotate it casually.
    email_index_key: str | None = None
    access_token_minutes: int = 15
    refresh_token_days: int = 30
    password_min_length: int = 10

    # Shared secret the Test & Validation Console sends as X-Console-Token
    # (tester role). Local development only (env=dev); elsewhere the console signs in with an account.
    console_api_token: str | None = None
    # Tester endpoints (console previews, collection, questions) exist in dev and staging only;
    # true also serves them in prod, still behind the tester/admin role (self-hosted console).
    internal_endpoints_in_prod: bool = False

    # ---- HTTP hardening ----
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Exact web origins allowed by CORS (JSON list in the env var)",
    )
    max_body_bytes: int = 64 * 1024
    rate_limit_enabled: bool = True
    rate_limit_ip_per_minute: int = 600
    rate_limit_user_per_minute: int = 300
    rate_limit_heavy_per_minute: int = 30  # questions, matching, PNG images

    # ---- observability ----
    log_json: bool = True
    sentry_dsn: str | None = None
    sentry_traces_sample_rate: float = 0.0

    # ---- privacy ----
    grievance_contact: str = "grievance@example.invalid"  # owner to set (DPDP)
    deletion_backup_days: int = 30
    # ---- data collection (accuracy programme, Step 2) ----
    # Where participants open their one-time link: this API's public address
    # (local now; the staging address once Stage 9 deploys it).
    participant_base_url: str = "http://127.0.0.1:8000"

    # Version fields carried on every result (CLAUDE.md Part 3, rule 4).
    # None = the version of the loaded rules/library (see api.deps.active_ruleset_version).
    ruleset_version: str | None = None
    # None = the version of the loaded content/templates set (_meta.yaml).
    template_version: str | None = None
    model_version: str = "none"

    # Optional LLM rephrasing of horoscope summaries (llm.rephrase; off by
    # default). Facts are checked; failures fall back to the template text.
    llm_rephrase: bool = False
    llm_model: str = "claude-opus-5-5"
    # Optional LLM question classifier (Stage 7A; off by default). Used only
    # when the keyword rules are unsure; returns {topic, question_type,
    # time_range} only. Timings always come from the engine.
    question_llm: bool = False


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings (cached)."""
    return Settings()
