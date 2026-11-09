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

    # Version fields carried on every result (CLAUDE.md Part 3, rule 4).
    ruleset_version: str = "0.0.0"
    template_version: str = "0.0.0"
    model_version: str = "none"


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings (cached)."""
    return Settings()
