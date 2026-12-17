from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.application.use_cases.importacao_pdf_use_cases import PdfImportItemResult
from app.domain.entities.produto import ProdutoEntity
from app.domain.enums import CategoriaEstoque


class ProdutoCreateRequest(BaseModel):
    nome: str = Field(min_length=1, max_length=255)
    categoria: CategoriaEstoque
    preco: Decimal = Field(ge=Decimal("0"))
    quantidade: int = Field(ge=0)
    quantidade_minima: int = Field(ge=0)
    validade: date
    descricao: str | None = Field(default=None, max_length=500)
    numero_nf: str | None = Field(default=None, max_length=255)
    fornecedor: str | None = Field(default=None, max_length=255)


class ProdutoUpdateRequest(BaseModel):
    nome: str | None = Field(default=None, min_length=1, max_length=255)
    categoria: CategoriaEstoque | None = None
    preco: Decimal | None = Field(default=None, ge=Decimal("0"))
    quantidade: int | None = Field(default=None, ge=0)
    quantidade_minima: int | None = Field(default=None, ge=0)
    validade: date | None = None
    descricao: str | None = Field(default=None, max_length=500)
    numero_nf: str | None = Field(default=None, max_length=255)
    fornecedor: str | None = Field(default=None, max_length=255)


class EstoqueResponse(BaseModel):
    id: int
    categoria: CategoriaEstoque
    quantidade: int
    atualizado_em: datetime | None = None


class ProdutoResponse(BaseModel):
    id: int
    nome: str
    preco: float
    descricao: str | None = None
    numero_nf: str | None = None
    validade: date
    fornecedor: str | None = None
    quantidade_minima: int
    estoque: EstoqueResponse
    baixo_estoque: bool
    expirando_em_breve: bool

    @classmethod
    def from_entity(cls, entity: ProdutoEntity) -> "ProdutoResponse":
        if entity.id is None or entity.estoque.id is None:
            raise ValueError("Produto ou estoque sem ID persistido.")
        return cls(
            id=entity.id,
            nome=entity.nome,
            preco=float(entity.preco),
            descricao=entity.descricao,
            numero_nf=entity.numero_nf,
            validade=entity.validade,
            fornecedor=entity.fornecedor,
            quantidade_minima=entity.quantidade_minima,
            estoque=EstoqueResponse(
                id=entity.estoque.id,
                categoria=entity.estoque.categoria,
                quantidade=entity.estoque.quantidade,
                atualizado_em=entity.estoque.atualizado_em,
            ),
            baixo_estoque=entity.is_low_stock,
            expirando_em_breve=entity.is_expiring_soon(),
        )


class CheckoutItemRequest(BaseModel):
    produto_id: int = Field(gt=0)
    quantidade: int = Field(gt=0)


class CheckoutBatchRequest(BaseModel):
    itens: list[CheckoutItemRequest] = Field(min_length=1)


class CheckoutResponse(BaseModel):
    mensagem: str
    itens_processados: int
    produtos_atualizados: list[ProdutoResponse]


class PdfImportItemResponse(BaseModel):
    arquivo: str
    nome_produto: str | None = None
    cadastrado: bool
    mensagem: str
    produto_id: int | None = None

    @classmethod
    def from_result(cls, result: PdfImportItemResult) -> "PdfImportItemResponse":
        return cls(
            arquivo=result.arquivo,
            nome_produto=result.nome_produto,
            cadastrado=result.cadastrado,
            mensagem=result.mensagem,
            produto_id=result.produto_id,
        )


class EmailCollectResponse(BaseModel):
    total_processados: int
    cadastrados: int
    itens: list[PdfImportItemResponse]
