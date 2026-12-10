from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Prefijos que dan los proveedores (Neon, Render, Heroku) y que SQLAlchemy no asocia con psycopg 3.
_PLAIN_POSTGRES_PREFIXES = ("postgres://", "postgresql://")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Turing Tickets API"
    database_url: str = "postgresql+psycopg://tickets:tickets@localhost:5433/tickets"
    jwt_secret: str = "change-this-to-a-long-random-string"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]

    @field_validator("database_url")
    @classmethod
    def use_psycopg_driver(cls, value: str) -> str:
        """Acepta la URL tal como la copia el proveedor (postgresql://...) y le pone el driver psycopg."""
        for prefix in _PLAIN_POSTGRES_PREFIXES:
            if value.startswith(prefix):
                return "postgresql+psycopg://" + value.removeprefix(prefix)
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
