from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from app.domain.enums import CategoriaEstoque
from app.domain.exceptions import InsufficientStockError, ValidationDomainError


@dataclass
class EstoqueEntity:
    """Domain entity controlling stock quantity and category for a product."""

    id: int | None
    categoria: CategoriaEstoque
    quantidade: int
    atualizado_em: datetime | None = None

    def __post_init__(self) -> None:
        if self.quantidade < 0:
            raise ValidationDomainError("A quantidade em estoque não pode ser negativa.")

    def dar_baixa(self, quantidade_saida: int) -> None:
        if quantidade_saida <= 0:
            raise ValidationDomainError("A quantidade de saída deve ser maior que zero.")
        if quantidade_saida > self.quantidade:
            raise InsufficientStockError(
                f"Estoque insuficiente: disponível {self.quantidade}, "
                f"solicitado {quantidade_saida}."
            )
        self.quantidade -= quantidade_saida

    def adicionar(self, quantidade_entrada: int) -> None:
        if quantidade_entrada <= 0:
            raise ValidationDomainError("A quantidade de entrada deve ser maior que zero.")
        self.quantidade += quantidade_entrada


@dataclass
class ProdutoEntity:
    """Domain entity representing a product and its associated stock."""

    id: int | None
    nome: str
    preco: Decimal
    validade: date
    quantidade_minima: int
    estoque: EstoqueEntity
    descricao: str | None = None
    numero_nf: str | None = None
    fornecedor: str | None = None
    criado_em: datetime | None = None

    def __post_init__(self) -> None:
        if not self.nome or not self.nome.strip():
            raise ValidationDomainError("O nome do produto é obrigatório.")
        if self.preco < Decimal("0"):
            raise ValidationDomainError("O preço do produto não pode ser negativo.")
        if self.quantidade_minima < 0:
            raise ValidationDomainError("A quantidade mínima não pode ser negativa.")

    @property
    def is_low_stock(self) -> bool:
        return self.estoque.quantidade <= self.quantidade_minima

    def days_until_expiry(self, reference_date: date | None = None) -> int:
        ref = reference_date or date.today()
        return (self.validade - ref).days

    def is_expiring_soon(self, days_threshold: int = 3, reference_date: date | None = None) -> bool:
        days = self.days_until_expiry(reference_date)
        return 0 <= days <= days_threshold
