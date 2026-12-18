from collections.abc import Generator
from typing import Any

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings


def get_postgres_connect_args(url: str) -> dict[str, Any]:
    """Return psycopg v3 connect_args compatible with NeonTech PgBouncer (-pooler)."""
    if "-pooler" in url:
        # Disable server-side prepared statements in PgBouncer transaction pooling mode
        return {"prepare_threshold": None}
    return {}


def build_engine(settings: Settings | None = None) -> Engine:
    """Create a SQLAlchemy 2.0 engine configured for NeonTech PostgreSQL or SQLite."""
    cfg = settings or get_settings()
    url = cfg.database_url

    if url.startswith("sqlite"):
        return create_engine(
            url,
            connect_args={"check_same_thread": False},
            future=True,
        )

    # Serverless-safe pooling for NeonTech PostgreSQL (pooled or direct)
    return create_engine(
        url,
        connect_args=get_postgres_connect_args(url),
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        pool_recycle=300,
        future=True,
    )


engine = build_engine()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)


def get_db_session() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a scoped SQLAlchemy session."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
