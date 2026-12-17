from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.domain.entities.movimentacao import MovimentacaoEntity
from app.domain.entities.produto import EstoqueEntity, ProdutoEntity
from app.domain.enums import CategoriaEstoque, TipoMovimentacao
from app.domain.exceptions import NotFoundError
from app.domain.repositories.produto_repository import ProdutoRepository
from app.infrastructure.database.models import EstoqueORM, MovimentacaoORM, ProdutoORM


class SQLAlchemyProdutoRepository(ProdutoRepository):
    """Concrete SQLAlchemy 2.0 implementation of ProdutoRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _to_entity(model: ProdutoORM) -> ProdutoEntity:
        estoque = EstoqueEntity(
            id=model.estoque.id,
            categoria=CategoriaEstoque(model.estoque.categoria),
            quantidade=model.estoque.quantidade,
            atualizado_em=model.estoque.atualizado_em,
        )
        return ProdutoEntity(
            id=model.id,
            nome=model.nome,
            preco=Decimal(str(model.preco)),
            validade=model.validade,
            quantidade_minima=model.quantidade_minima,
            estoque=estoque,
            descricao=model.descricao,
            numero_nf=model.numero_nf,
            fornecedor=model.fornecedor,
            criado_em=model.criado_em,
        )

    def create(self, produto: ProdutoEntity) -> ProdutoEntity:
        estoque_model = EstoqueORM(
            categoria=produto.estoque.categoria.value,
            quantidade=produto.estoque.quantidade,
        )
        produto_model = ProdutoORM(
            nome=produto.nome.strip(),
            preco=produto.preco,
            descricao=produto.descricao,
            numero_nf=produto.numero_nf.strip() if produto.numero_nf else None,
            validade=produto.validade,
            fornecedor=produto.fornecedor,
            quantidade_minima=produto.quantidade_minima,
            estoque=estoque_model,
        )
        self._session.add(produto_model)
        self._session.commit()
        self._session.refresh(produto_model)
        return self._to_entity(produto_model)

    def get_by_id(self, produto_id: int) -> ProdutoEntity | None:
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(ProdutoORM.id == produto_id)
        )
        model = self._session.scalar(stmt)
        return self._to_entity(model) if model else None

    def get_by_name(self, nome: str) -> ProdutoEntity | None:
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(func.lower(ProdutoORM.nome) == nome.strip().lower())
        )
        model = self._session.scalar(stmt)
        return self._to_entity(model) if model else None

    def get_by_numero_nf(self, numero_nf: str) -> ProdutoEntity | None:
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(ProdutoORM.numero_nf == numero_nf.strip())
        )
        model = self._session.scalar(stmt)
        return self._to_entity(model) if model else None

    def list_all(self) -> list[ProdutoEntity]:
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .order_by(ProdutoORM.id.desc())
        )
        models = self._session.scalars(stmt).all()
        return [self._to_entity(m) for m in models]

    def search_by_name(self, nome_parcial: str) -> list[ProdutoEntity]:
        pattern = f"%{nome_parcial.strip().lower()}%"
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(func.lower(ProdutoORM.nome).like(pattern))
            .order_by(ProdutoORM.nome.asc())
        )
        models = self._session.scalars(stmt).all()
        return [self._to_entity(m) for m in models]

    def update(self, produto: ProdutoEntity) -> ProdutoEntity:
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(ProdutoORM.id == produto.id)
        )
        model = self._session.scalar(stmt)
        if model is None:
            raise NotFoundError("Produto não encontrado.")

        model.nome = produto.nome.strip()
        model.preco = produto.preco
        model.descricao = produto.descricao
        model.numero_nf = produto.numero_nf.strip() if produto.numero_nf else None
        model.validade = produto.validade
        model.fornecedor = produto.fornecedor
        model.quantidade_minima = produto.quantidade_minima
        model.estoque.categoria = produto.estoque.categoria.value
        model.estoque.quantidade = produto.estoque.quantidade

        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def delete(self, produto_id: int) -> bool:
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(ProdutoORM.id == produto_id)
        )
        model = self._session.scalar(stmt)
        if model is None:
            return False
        estoque = model.estoque
        self._session.delete(model)
        if estoque is not None:
            self._session.delete(estoque)
        self._session.commit()
        return True

    def register_stock_exit(
        self, produto_id: int, quantidade: int
    ) -> tuple[ProdutoEntity, MovimentacaoEntity]:
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(ProdutoORM.id == produto_id)
        )
        model = self._session.scalar(stmt)
        if model is None:
            raise NotFoundError(f"Produto com ID {produto_id} não encontrado.")

        entity = self._to_entity(model)
        entity.estoque.dar_baixa(quantidade)

        model.estoque.quantidade = entity.estoque.quantidade
        mov_model = MovimentacaoORM(
            produto_id=model.id,
            quantidade=quantidade,
            tipo=TipoMovimentacao.SAIDA.value,
        )
        self._session.add(mov_model)
        self._session.commit()
        self._session.refresh(model)
        self._session.refresh(mov_model)

        mov_entity = MovimentacaoEntity(
            id=mov_model.id,
            produto_id=mov_model.produto_id,
            quantidade=mov_model.quantidade,
            tipo=TipoMovimentacao(mov_model.tipo),
            data_movimentacao=mov_model.data_movimentacao,
        )
        return self._to_entity(model), mov_entity

    def list_low_stock(self, limite_minimo: int | None = None) -> list[ProdutoEntity]:
        condition = EstoqueORM.quantidade <= ProdutoORM.quantidade_minima
        if limite_minimo is not None:
            condition = or_(condition, EstoqueORM.quantidade <= limite_minimo)

        stmt = (
            select(ProdutoORM)
            .join(EstoqueORM, ProdutoORM.estoque_id == EstoqueORM.id)
            .options(joinedload(ProdutoORM.estoque))
            .where(condition)
            .order_by(EstoqueORM.quantidade.asc())
        )
        models = self._session.scalars(stmt).all()
        return [self._to_entity(m) for m in models]

    def list_expiring_soon(
        self, dias_alerta: int, reference_date: date | None = None
    ) -> list[ProdutoEntity]:
        ref = reference_date or date.today()
        limit_date = ref + timedelta(days=dias_alerta)
        stmt = (
            select(ProdutoORM)
            .options(joinedload(ProdutoORM.estoque))
            .where(ProdutoORM.validade >= ref, ProdutoORM.validade <= limit_date)
            .order_by(ProdutoORM.validade.asc())
        )
        models = self._session.scalars(stmt).all()
        return [self._to_entity(m) for m in models]
