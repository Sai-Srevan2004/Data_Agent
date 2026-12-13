from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_PORTS = {"mysql": 3306, "postgresql": 5432}


class Settings(BaseSettings):
    GROQ_API_KEY: SecretStr
    LLM_NAME: str

    DB_DIALECT: Literal["mysql", "postgresql"] = "mysql"
    DB_HOST: str
    DB_PORT: int | None = None  # defaults to 3306 (mysql) / 5432 (postgresql)
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: SecretStr
    DB_SCHEMA: str | None = None  # PostgreSQL only, defaults to "public"
    DB_QUERY_TIMEOUT_SECONDS: int = 15

    SCHEMA_EXCLUDE_TABLES: list[str] = []
    SCHEMA_INCLUDE_VIEWS: bool = True

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @model_validator(mode="after")
    def _set_default_port(self) -> "Settings":
        if self.DB_PORT is None:
            self.DB_PORT = DEFAULT_PORTS[self.DB_DIALECT]
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()