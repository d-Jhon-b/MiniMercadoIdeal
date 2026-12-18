from sqlalchemy.orm import Session

from app.core.config import Settings
from app.infrastructure.database.session import get_postgres_connect_args
from app.infrastructure.repositories.usuario_repository_impl import SQLAlchemyUsuarioRepository
from app.main import seed_initial_admin


def test_neon_pooler_disables_prepared_statements() -> None:
    pooled = (
        "postgresql+psycopg://user:pass@ep-test-pooler.sa-east-1.aws.neon.tech/neondb"
        "?sslmode=require&channel_binding=require"
    )
    direct = "postgresql+psycopg://user:pass@ep-test.sa-east-1.aws.neon.tech/neondb?sslmode=require"

    assert get_postgres_connect_args(pooled) == {"prepare_threshold": None}
    assert get_postgres_connect_args(direct) == {}


def test_direct_database_url_overrides_alembic_url() -> None:
    cfg = Settings(
        database_url="postgresql://user:pass@ep-x-pooler.neon.tech/neondb?sslmode=require",
        direct_database_url="postgresql://user:pass@ep-x.neon.tech/neondb?sslmode=require",
        secret_key="a" * 32,
    )
    assert cfg.uses_pgbouncer_pooler is True
    assert cfg.database_url.startswith("postgresql+psycopg://")
    assert cfg.alembic_database_url == (
        "postgresql+psycopg://user:pass@ep-x.neon.tech/neondb?sslmode=require"
    )


def test_seed_initial_admin_runs_only_once_on_empty_database(db_session: Session) -> None:
    cfg = Settings(
        app_env="production",
        database_url="sqlite:///:memory:",
        secret_key="a" * 32,
        admin_seed_email="admin.seed@ideal.com",
        admin_seed_password="AdminSeedPassword123",
    )

    assert seed_initial_admin(db_session, cfg) is True
    # Running a second time must be idempotent and return False
    assert seed_initial_admin(db_session, cfg) is False

    repo = SQLAlchemyUsuarioRepository(db_session)
    created = repo.get_by_email("admin.seed@ideal.com")
    assert created is not None
    assert created.is_admin is True
