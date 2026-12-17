from abc import ABC, abstractmethod
from datetime import date

from app.domain.entities.movimentacao import MovimentacaoEntity
from app.domain.entities.produto import ProdutoEntity


class ProdutoRepository(ABC):
    """Abstract repository port for product, stock, and movement persistence."""

    @abstractmethod
    def create(self, produto: ProdutoEntity) -> ProdutoEntity: ...

    @abstractmethod
    def get_by_id(self, produto_id: int) -> ProdutoEntity | None: ...

    @abstractmethod
    def get_by_name(self, nome: str) -> ProdutoEntity | None: ...

    @abstractmethod
    def get_by_numero_nf(self, numero_nf: str) -> ProdutoEntity | None: ...

    @abstractmethod
    def list_all(self) -> list[ProdutoEntity]: ...

    @abstractmethod
    def search_by_name(self, nome_parcial: str) -> list[ProdutoEntity]: ...

    @abstractmethod
    def update(self, produto: ProdutoEntity) -> ProdutoEntity: ...

    @abstractmethod
    def delete(self, produto_id: int) -> bool: ...

    @abstractmethod
    def register_stock_exit(
        self, produto_id: int, quantidade: int
    ) -> tuple[ProdutoEntity, MovimentacaoEntity]: ...

    @abstractmethod
    def list_low_stock(self, limite_minimo: int | None = None) -> list[ProdutoEntity]: ...

    @abstractmethod
    def list_expiring_soon(
        self, dias_alerta: int, reference_date: date | None = None
    ) -> list[ProdutoEntity]: ...
