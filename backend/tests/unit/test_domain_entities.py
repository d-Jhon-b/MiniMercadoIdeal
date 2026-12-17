from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.core.config import Settings
from app.domain.entities.produto import EstoqueEntity, ProdutoEntity
from app.domain.entities.usuario import UsuarioEntity
from app.domain.enums import CategoriaEstoque, UserRole
from app.domain.exceptions import InsufficientStockError, ValidationDomainError


def test_estoque_dar_baixa_reduces_quantity() -> None:
    estoque = EstoqueEntity(id=1, categoria=CategoriaEstoque.BEBIDAS, quantidade=20)
    estoque.dar_baixa(5)
    assert estoque.quantidade == 15


def test_estoque_dar_baixa_rejects_insufficient_stock() -> None:
    estoque = EstoqueEntity(id=1, categoria=CategoriaEstoque.ALIMENTOS, quantidade=3)
    with pytest.raises(InsufficientStockError):
        estoque.dar_baixa(4)


def test_estoque_rejects_negative_initial_quantity() -> None:
    with pytest.raises(ValidationDomainError):
        EstoqueEntity(id=None, categoria=CategoriaEstoque.LATICINIOS, quantidade=-1)


def test_produto_low_stock_and_expiry_rules() -> None:
    today = date(2026, 12, 17)
    estoque = EstoqueEntity(id=1, categoria=CategoriaEstoque.LATICINIOS, quantidade=5)
    produto = ProdutoEntity(
        id=1,
        nome="Queijo Minas Frescal",
        preco=Decimal("24.90"),
        validade=today + timedelta(days=2),
        quantidade_minima=5,
        estoque=estoque,
    )
    assert produto.is_low_stock is True
    assert produto.is_expiring_soon(days_threshold=3, reference_date=today) is True
    assert produto.is_expiring_soon(days_threshold=1, reference_date=today) is False


def test_usuario_ownership_and_admin_permissions() -> None:
    admin = UsuarioEntity(id=1, email="admin@test.com", senha_hash="hash", role=UserRole.ADMIN)
    operador = UsuarioEntity(id=2, email="op@test.com", senha_hash="hash", role=UserRole.OPERADOR)

    assert admin.can_manage_user(2) is True
    assert operador.can_manage_user(2) is True
    assert operador.can_manage_user(1) is False


def test_settings_normalizes_neon_postgres_url() -> None:
    cfg = Settings(
        database_url="postgres://user:pass@ep-test.neon.tech/neondb?sslmode=require",
        secret_key="a" * 32,
    )
    assert cfg.database_url.startswith("postgresql+psycopg://")
