from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, read from environment variables (and an optional .env file).

    `database_url` has no default on purpose: the app refuses to start without it,
    so a real connection string is never baked into the code.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Belas Automation API"
    environment: str = "development"
    debug: bool = False
    database_url: str


@lru_cache
def get_settings() -> Settings:
    return Settings()
