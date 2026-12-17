from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.domain.repositories.notificacao_repository import NotificacaoRepository
from app.infrastructure.database.models import NotificacaoLidaORM


class SQLAlchemyNotificacaoRepository(NotificacaoRepository):
    """Concrete SQLAlchemy 2.0 implementation of NotificacaoRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_read_ids_for_user(self, user_id: int) -> set[str]:
        stmt = select(NotificacaoLidaORM.notificacao_id).where(
            NotificacaoLidaORM.usuario_id == user_id
        )
        return set(self._session.scalars(stmt).all())

    def mark_as_read(self, user_id: int, notificacao_id: str) -> None:
        existing = self._session.get(NotificacaoLidaORM, (notificacao_id, user_id))
        if existing is None:
            self._session.add(NotificacaoLidaORM(notificacao_id=notificacao_id, usuario_id=user_id))
            self._session.commit()

    def mark_many_as_read(self, user_id: int, notificacao_ids: list[str]) -> int:
        existing = self.get_read_ids_for_user(user_id)
        to_insert = [nid for nid in set(notificacao_ids) if nid not in existing]
        for nid in to_insert:
            self._session.add(NotificacaoLidaORM(notificacao_id=nid, usuario_id=user_id))
        if to_insert:
            self._session.commit()
        return len(to_insert)

    def cleanup_older_than(self, days: int = 30) -> int:
        cutoff = datetime.now(UTC) - timedelta(days=days)
        stmt = delete(NotificacaoLidaORM).where(NotificacaoLidaORM.data_leitura < cutoff)
        result = self._session.execute(stmt)
        self._session.commit()
        return int(result.rowcount or 0)
