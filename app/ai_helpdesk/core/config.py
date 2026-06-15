from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the AI help desk service."""

    model_config = SettingsConfigDict(
        env_prefix="AI_HELPDESK_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Self-Hosted AI Helpdesk"
    environment: str = Field(default="local", description="Runtime environment name.")

    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Base URL for the local Ollama API.",
    )
    ollama_model: str = Field(
        default="gemma4:e4b",
        description="Default local model used for ticket triage.",
    )

    chatwoot_base_url: str = Field(
        default="http://localhost:3080",
        description="Base URL for the local Chatwoot instance.",
    )
    chatwoot_account_id: int | None = Field(
        default=None,
        description="Numeric Chatwoot account ID used for API write-back.",
    )
    chatwoot_api_access_token: str | None = Field(
        default=None,
        description="Chatwoot profile API access token used for API write-back.",
    )

    request_timeout_seconds: float = Field(
        default=30.0,
        gt=0,
        description="HTTP timeout used for local service calls.",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
