from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    GROQ_API_KEY: SecretStr
    LLM_NAME: str

    DB_HOST: str
    DB_PORT: int = 3306
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: SecretStr
    DB_QUERY_TIMEOUT_SECONDS: int = 15

    # Tables and columns the agent must never see, query or return.
    SCHEMA_EXCLUDE_TABLES: list[str] = []
    SCHEMA_EXCLUDE_COLUMNS: list[str] = ["customers.email"]  # "table.column", e.g. ["customers.email"]
    SCHEMA_INCLUDE_VIEWS: bool = True

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()