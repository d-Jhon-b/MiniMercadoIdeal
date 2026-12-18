from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _normalize_pg_url(value: str) -> str:
    if value.startswith("postgres://"):
        return value.replace("postgres://", "postgresql+psycopg://", 1)
    if value.startswith("postgresql://") and "+psycopg" not in value:
        return value.replace("postgresql://", "postgresql+psycopg://", 1)
    return value


class Settings(BaseSettings):
    """Centralized application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "Mini Mercado Ideal API"
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = False

    # NeonTech PostgreSQL (pooled or direct) or SQLite for tests
    database_url: str = Field(
        default="sqlite:///./mini_mercado_dev.db",
        description="SQLAlchemy database connection URI",
    )
    direct_database_url: str | None = Field(
        default=None,
        description="Optional unpooled NeonTech URI used exclusively by Alembic migrations",
    )

    # Security / JWT
    secret_key: str = Field(
        default="change-me-in-production-at-least-32-chars-secret-key",
        min_length=32,
    )
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    # CORS
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Optional seed admin user on startup
    admin_seed_email: str | None = None
    admin_seed_password: str | None = None

    # Optional IMAP email invoice collector
    imap_enabled: bool = False
    imap_server: str = "imap.gmail.com"
    imap_port: int = 993
    imap_email: str | None = None
    imap_password: str | None = None
    imap_max_emails: int = 5

    # Upload limits
    max_pdf_upload_bytes: int = 5 * 1024 * 1024  # 5 MB

    @field_validator("database_url")
    @classmethod
    def normalize_postgres_url(cls, value: str) -> str:
        return _normalize_pg_url(value)

    @field_validator("direct_database_url")
    @classmethod
    def normalize_direct_postgres_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return _normalize_pg_url(value.strip())

    @property
    def alembic_database_url(self) -> str:
        return self.direct_database_url or self.database_url

    @property
    def uses_pgbouncer_pooler(self) -> bool:
        return "-pooler" in self.database_url

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
