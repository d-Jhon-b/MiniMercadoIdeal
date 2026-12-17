from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.entities.atividade import AtividadeEntity
from app.domain.enums import TipoAtividade, TipoMovimentacao
from app.domain.repositories.dashboard_repository import DashboardRepository
from app.infrastructure.database.models import (
    AtividadeORM,
    EstoqueORM,
    MovimentacaoORM,
    ProdutoORM,
)


class SQLAlchemyDashboardRepository(DashboardRepository):
    """Concrete SQLAlchemy 2.0 implementation of DashboardRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _to_entity(model: AtividadeORM) -> AtividadeEntity:
        return AtividadeEntity(
            id=model.id,
            tipo=TipoAtividade(model.tipo),
            descricao=model.descricao,
            quantidade=model.quantidade,
            data_hora=model.data_hora,
        )

    def count_total_products(self) -> int:
        stmt = select(func.count(ProdutoORM.id))
        return int(self._session.scalar(stmt) or 0)

    def count_low_stock_products(self) -> int:
        stmt = (
            select(func.count(ProdutoORM.id))
            .join(EstoqueORM, ProdutoORM.estoque_id == EstoqueORM.id)
            .where(EstoqueORM.quantidade <= ProdutoORM.quantidade_minima)
        )
        return int(self._session.scalar(stmt) or 0)

    def sum_product_outputs(self) -> int:
        stmt = select(func.coalesce(func.sum(MovimentacaoORM.quantidade), 0)).where(
            MovimentacaoORM.tipo == TipoMovimentacao.SAIDA.value
        )
        return int(self._session.scalar(stmt) or 0)

    def create_activity(self, atividade: AtividadeEntity) -> AtividadeEntity:
        model = AtividadeORM(
            tipo=atividade.tipo.value,
            descricao=atividade.descricao,
            quantidade=atividade.quantidade,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def list_recent_activities(self, limit: int = 100) -> list[AtividadeEntity]:
        stmt = select(AtividadeORM).order_by(AtividadeORM.data_hora.desc()).limit(limit)
        models = self._session.scalars(stmt).all()
        return [self._to_entity(m) for m in models]
