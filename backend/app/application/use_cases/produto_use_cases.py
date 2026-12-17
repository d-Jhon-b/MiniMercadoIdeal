from datetime import date
from decimal import Decimal

from app.domain.entities.atividade import AtividadeEntity
from app.domain.entities.movimentacao import MovimentacaoEntity
from app.domain.entities.produto import EstoqueEntity, ProdutoEntity
from app.domain.enums import CategoriaEstoque, TipoAtividade
from app.domain.exceptions import ConflictError, NotFoundError
from app.domain.repositories.dashboard_repository import DashboardRepository
from app.domain.repositories.produto_repository import ProdutoRepository


class CreateProdutoUseCase:
    """Registers a new product and its initial stock, logging an audit activity."""

    def __init__(
        self,
        produto_repo: ProdutoRepository,
        dashboard_repo: DashboardRepository,
    ) -> None:
        self._produto_repo = produto_repo
        self._dashboard_repo = dashboard_repo

    def execute(
        self,
        *,
        nome: str,
        categoria: CategoriaEstoque,
        preco: Decimal,
        quantidade: int,
        quantidade_minima: int,
        validade: date,
        descricao: str | None = None,
        numero_nf: str | None = None,
        fornecedor: str | None = None,
    ) -> ProdutoEntity:
        if self._produto_repo.get_by_name(nome) is not None:
            raise ConflictError("Produto já cadastrado. Utilize a atualização para modificá-lo.")

        clean_nf = numero_nf.strip() if numero_nf else None
        if clean_nf and self._produto_repo.get_by_numero_nf(clean_nf) is not None:
            raise ConflictError(f"Número de Nota Fiscal '{clean_nf}' já está cadastrado.")

        estoque = EstoqueEntity(id=None, categoria=categoria, quantidade=quantidade)
        produto = ProdutoEntity(
            id=None,
            nome=nome.strip(),
            preco=preco,
            validade=validade,
            quantidade_minima=quantidade_minima,
            estoque=estoque,
            descricao=descricao,
            numero_nf=clean_nf,
            fornecedor=fornecedor,
        )
        created = self._produto_repo.create(produto)
        self._dashboard_repo.create_activity(
            AtividadeEntity(
                id=None,
                tipo=TipoAtividade.ADICAO,
                descricao=f"Produto '{created.nome}' cadastrado no estoque.",
                quantidade=created.estoque.quantidade,
            )
        )
        return created


class ListProdutosUseCase:
    def __init__(self, produto_repo: ProdutoRepository) -> None:
        self._produto_repo = produto_repo

    def execute(self) -> list[ProdutoEntity]:
        return self._produto_repo.list_all()


class SearchProdutosUseCase:
    def __init__(self, produto_repo: ProdutoRepository) -> None:
        self._produto_repo = produto_repo

    def execute(self, *, nome: str) -> list[ProdutoEntity]:
        return self._produto_repo.search_by_name(nome)


class UpdateProdutoUseCase:
    def __init__(
        self,
        produto_repo: ProdutoRepository,
        dashboard_repo: DashboardRepository,
    ) -> None:
        self._produto_repo = produto_repo
        self._dashboard_repo = dashboard_repo

    def execute(
        self,
        *,
        produto_id: int,
        nome: str | None = None,
        categoria: CategoriaEstoque | None = None,
        preco: Decimal | None = None,
        quantidade: int | None = None,
        quantidade_minima: int | None = None,
        validade: date | None = None,
        descricao: str | None = None,
        numero_nf: str | None = None,
        fornecedor: str | None = None,
    ) -> ProdutoEntity:
        existing = self._produto_repo.get_by_id(produto_id)
        if existing is None:
            raise NotFoundError(f"Produto com ID {produto_id} não encontrado.")

        if nome is not None:
            by_name = self._produto_repo.get_by_name(nome)
            if by_name is not None and by_name.id != existing.id:
                raise ConflictError("Já existe outro produto com este nome.")
            existing.nome = nome.strip()

        if numero_nf is not None:
            clean_nf = numero_nf.strip() or None
            if clean_nf:
                by_nf = self._produto_repo.get_by_numero_nf(clean_nf)
                if by_nf is not None and by_nf.id != existing.id:
                    raise ConflictError("Este número de Nota Fiscal pertence a outro produto.")
            existing.numero_nf = clean_nf

        if preco is not None:
            existing.preco = preco
        if validade is not None:
            existing.validade = validade
        if quantidade_minima is not None:
            existing.quantidade_minima = quantidade_minima
        if descricao is not None:
            existing.descricao = descricao
        if fornecedor is not None:
            existing.fornecedor = fornecedor

        updated_estoque = EstoqueEntity(
            id=existing.estoque.id,
            categoria=categoria or existing.estoque.categoria,
            quantidade=quantidade if quantidade is not None else existing.estoque.quantidade,
        )
        validated = ProdutoEntity(
            id=existing.id,
            nome=existing.nome,
            preco=existing.preco,
            validade=existing.validade,
            quantidade_minima=existing.quantidade_minima,
            estoque=updated_estoque,
            descricao=existing.descricao,
            numero_nf=existing.numero_nf,
            fornecedor=existing.fornecedor,
            criado_em=existing.criado_em,
        )

        saved = self._produto_repo.update(validated)
        self._dashboard_repo.create_activity(
            AtividadeEntity(
                id=None,
                tipo=TipoAtividade.ATUALIZACAO,
                descricao=f"Produto '{saved.nome}' atualizado no estoque.",
                quantidade=saved.estoque.quantidade,
            )
        )
        return saved


class DeleteProdutoUseCase:
    def __init__(
        self,
        produto_repo: ProdutoRepository,
        dashboard_repo: DashboardRepository,
    ) -> None:
        self._produto_repo = produto_repo
        self._dashboard_repo = dashboard_repo

    def execute(self, *, produto_id: int) -> None:
        existing = self._produto_repo.get_by_id(produto_id)
        if existing is None:
            raise NotFoundError(f"Produto com ID {produto_id} não encontrado.")
        deleted = self._produto_repo.delete(produto_id)
        if not deleted:
            raise NotFoundError(f"Produto com ID {produto_id} não encontrado.")
        self._dashboard_repo.create_activity(
            AtividadeEntity(
                id=None,
                tipo=TipoAtividade.EXCLUSAO,
                descricao=f"Produto '{existing.nome}' removido do estoque.",
                quantidade=existing.estoque.quantidade,
            )
        )


class CheckoutProdutoUseCase:
    """Atomically deducts stock for a single product exit and records audit trail."""

    def __init__(
        self,
        produto_repo: ProdutoRepository,
        dashboard_repo: DashboardRepository,
    ) -> None:
        self._produto_repo = produto_repo
        self._dashboard_repo = dashboard_repo

    def execute(
        self, *, produto_id: int, quantidade: int
    ) -> tuple[ProdutoEntity, MovimentacaoEntity]:
        produto, mov = self._produto_repo.register_stock_exit(produto_id, quantidade)
        self._dashboard_repo.create_activity(
            AtividadeEntity(
                id=None,
                tipo=TipoAtividade.SAIDA,
                descricao=f"Saída de {quantidade} un. do produto '{produto.nome}'.",
                quantidade=quantidade,
            )
        )
        return produto, mov
