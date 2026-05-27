from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Micro-Brand Passport Engine"
    app_version: str = "0.1.0"
    enable_llm: bool = False
    llm_api_key: SecretStr | None = None
    llm_base_url: str = "https://api.example.com/v1"
    llm_model: str = "provider-model-name"
    llm_timeout_seconds: float = Field(default=30.0, gt=0.0, le=120.0)
    allowed_origins: str = "http://127.0.0.1:3000,http://localhost:3000"
    rate_limit_requests: int = Field(default=60, ge=1, le=10_000)
    rate_limit_window_seconds: int = Field(default=60, ge=1, le=3_600)
    cache_ttl_seconds: int = Field(default=300, ge=1, le=86_400)
    cache_max_entries: int = Field(default=256, ge=1, le=100_000)
    log_level: str = "INFO"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
