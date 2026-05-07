"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    database_url: str = "sqlite+aiosqlite:///./production.db"
    redis_url: str = "redis://localhost:6379"
    api_title: str = "Production API"
    api_version: str = "1.0.0"
    cache_ttl_seconds: int = 300
    debug: bool = False


settings = Settings()
