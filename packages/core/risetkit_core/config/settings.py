"""Typed application configuration.

Loaded from environment variables (and an optional .env file). This module is
framework-free: it uses pydantic-settings only for parsing and validation.
Secrets are read here, on the server, and are never serialised to clients.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the RisetKit backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "RisetKit"
    environment: str = Field(default="development", alias="RISETKIT_ENV")
    api_host: str = Field(default="0.0.0.0", alias="RISETKIT_API_HOST")
    api_port: int = Field(default=8000, alias="RISETKIT_API_PORT")
    data_dir: Path = Field(default=Path("./data"), alias="RISETKIT_DATA_DIR")
    max_upload_mb: int = Field(default=50, alias="RISETKIT_MAX_UPLOAD_MB")
    default_locale: str = Field(default="en", alias="RISETKIT_DEFAULT_LOCALE")

    database_url: str = Field(
        default="postgresql+psycopg://risetkit:change-me@db:5432/risetkit",
        alias="DATABASE_URL",
    )
    secret_key: str = Field(
        default="replace-with-a-long-random-secret", alias="RISETKIT_SECRET_KEY"
    )
    auth_required: bool = Field(default=True, alias="RISETKIT_AUTH_REQUIRED")

    openalex_api_key: str = Field(default="", alias="OPENALEX_API_KEY")
    crossref_mailto: str = Field(default="", alias="CROSSREF_MAILTO")

    llm_provider: str = Field(default="openai-compatible", alias="LLM_PROVIDER")
    llm_model: str = Field(default="", alias="LLM_MODEL")
    llm_base_url: str = Field(default="", alias="LLM_BASE_URL")
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")

    @field_validator("default_locale")
    @classmethod
    def _validate_locale(cls, value: str) -> str:
        if value not in {"en", "id"}:
            raise ValueError("RISETKIT_DEFAULT_LOCALE must be 'en' or 'id'")
        return value

    @field_validator("max_upload_mb")
    @classmethod
    def _validate_upload_limit(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("RISETKIT_MAX_UPLOAD_MB must be positive")
        return value

    @property
    def is_localhost(self) -> bool:
        """Whether the API is likely running on a local-only instance."""
        return self.api_host in {"127.0.0.1", "localhost", "0.0.0.0"}


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (single source of truth)."""
    return Settings()
