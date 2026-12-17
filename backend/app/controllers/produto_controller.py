from datetime import date
from decimal import Decimal

from app.application.use_cases.importacao_pdf_use_cases import (
    CollectEmailInvoicesUseCase,
    ImportPdfUploadUseCase,
    PdfImportItemResult,
)
from app.application.use_cases.produto_use_cases import (
    CheckoutProdutoUseCase,
    CreateProdutoUseCase,
    DeleteProdutoUseCase,
    ListProdutosUseCase,
    SearchProdutosUseCase,
    UpdateProdutoUseCase,
)
from app.domain.entities.movimentacao import MovimentacaoEntity
from app.domain.entities.produto import ProdutoEntity
from app.domain.enums import CategoriaEstoque


class ProdutoController:
    """MVC Controller coordinating product, stock, checkout, and PDF import flows."""

    def __init__(
        self,
        create_uc: CreateProdutoUseCase,
        list_uc: ListProdutosUseCase,
        search_uc: SearchProdutosUseCase,
        update_uc: UpdateProdutoUseCase,
        delete_uc: DeleteProdutoUseCase,
        checkout_uc: CheckoutProdutoUseCase,
        import_pdf_uc: ImportPdfUploadUseCase,
        collect_email_uc: CollectEmailInvoicesUseCase,
    ) -> None:
        self._create_uc = create_uc
        self._list_uc = list_uc
        self._search_uc = search_uc
        self._update_uc = update_uc
        self._delete_uc = delete_uc
        self._checkout_uc = checkout_uc
        self._import_pdf_uc = import_pdf_uc
        self._collect_email_uc = collect_email_uc

    def create(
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
        return self._create_uc.execute(
            nome=nome,
            categoria=categoria,
            preco=preco,
            quantidade=quantidade,
            quantidade_minima=quantidade_minima,
            validade=validade,
            descricao=descricao,
            numero_nf=numero_nf,
            fornecedor=fornecedor,
        )

    def list_all(self) -> list[ProdutoEntity]:
        return self._list_uc.execute()

    def search(self, *, nome: str) -> list[ProdutoEntity]:
        return self._search_uc.execute(nome=nome)

    def update(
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
        return self._update_uc.execute(
            produto_id=produto_id,
            nome=nome,
            categoria=categoria,
            preco=preco,
            quantidade=quantidade,
            quantidade_minima=quantidade_minima,
            validade=validade,
            descricao=descricao,
            numero_nf=numero_nf,
            fornecedor=fornecedor,
        )

    def delete(self, *, produto_id: int) -> None:
        self._delete_uc.execute(produto_id=produto_id)

    def checkout_item(
        self, *, produto_id: int, quantidade: int
    ) -> tuple[ProdutoEntity, MovimentacaoEntity]:
        return self._checkout_uc.execute(produto_id=produto_id, quantidade=quantidade)

    def import_pdf(self, *, filename: str, content: bytes) -> PdfImportItemResult:
        return self._import_pdf_uc.execute(filename=filename, content=content)

    def collect_emails(self) -> list[PdfImportItemResult]:
        return self._collect_email_uc.execute()
