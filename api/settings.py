"""Runtime configuration, read from environment variables (12-factor).

Shared by the API and the Celery workers. Defaults suit local docker-compose;
production values come from AWS Secrets Manager via the task environment.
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

    # Field-level encryption key: base64 of 32 random bytes (AES-256-GCM).
    # Required outside dev/test; moves to AWS KMS in Stage 9.
    field_encryption_key: str | None = None
    field_encryption_key_id: int = 1
    chart_cache_ttl_seconds: int = 30 * 24 * 3600

    # Shared secret the internal Test & Validation Console sends as
    # X-Console-Token. Accepted only in dev and staging (never prod); grants
    # the tester role. Replaced by Firebase tester claims in Stage 8.
    console_api_token: str | None = None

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
