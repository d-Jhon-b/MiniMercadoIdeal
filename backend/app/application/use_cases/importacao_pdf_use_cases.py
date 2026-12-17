from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from app.application.ports.external_ports import (
    EmailInvoiceCollectorPort,
    ExtractedInvoiceProduct,
    PdfParserPort,
)
from app.application.use_cases.produto_use_cases import CreateProdutoUseCase
from app.domain.enums import CategoriaEstoque
from app.domain.exceptions import DomainError


@dataclass(frozen=True)
class PdfImportItemResult:
    arquivo: str
    nome_produto: str | None
    cadastrado: bool
    mensagem: str
    produto_id: int | None = None


class ImportPdfUploadUseCase:
    """Parses a single uploaded PDF in memory and registers the extracted product."""

    def __init__(
        self,
        pdf_parser: PdfParserPort,
        create_produto_use_case: CreateProdutoUseCase,
    ) -> None:
        self._pdf_parser = pdf_parser
        self._create_produto_use_case = create_produto_use_case

    @staticmethod
    def _resolve_categoria(raw: str | None) -> CategoriaEstoque:
        if not raw:
            return CategoriaEstoque.ALIMENTOS
        normalized = raw.strip().lower()
        for item in CategoriaEstoque:
            if item.value.lower() == normalized:
                return item
        return CategoriaEstoque.ALIMENTOS

    def _register_extracted(self, extracted: ExtractedInvoiceProduct) -> PdfImportItemResult:
        if not extracted.nome_produto:
            return PdfImportItemResult(
                arquivo=extracted.arquivo,
                nome_produto=None,
                cadastrado=False,
                mensagem="Não foi possível identificar o nome do produto no PDF.",
            )

        try:
            created = self._create_produto_use_case.execute(
                nome=extracted.nome_produto,
                categoria=self._resolve_categoria(extracted.categoria),
                preco=extracted.preco if extracted.preco is not None else Decimal("0.00"),
                quantidade=extracted.quantidade if extracted.quantidade is not None else 1,
                quantidade_minima=(
                    extracted.quantidade_minima if extracted.quantidade_minima is not None else 1
                ),
                validade=extracted.validade or (date.today() + timedelta(days=30)),
                descricao=extracted.descricao,
                numero_nf=extracted.numero_nf,
                fornecedor=extracted.fornecedor,
            )
            return PdfImportItemResult(
                arquivo=extracted.arquivo,
                nome_produto=created.nome,
                cadastrado=True,
                mensagem="Produto extraído e cadastrado com sucesso.",
                produto_id=created.id,
            )
        except DomainError as exc:
            return PdfImportItemResult(
                arquivo=extracted.arquivo,
                nome_produto=extracted.nome_produto,
                cadastrado=False,
                mensagem=exc.message,
            )

    def execute(self, *, filename: str, content: bytes) -> PdfImportItemResult:
        extracted = self._pdf_parser.parse_pdf_bytes(filename=filename, content=content)
        return self._register_extracted(extracted)


class CollectEmailInvoicesUseCase:
    """Collects invoice PDFs via optional IMAP adapter and imports them in memory."""

    def __init__(
        self,
        email_collector: EmailInvoiceCollectorPort,
        import_pdf_use_case: ImportPdfUploadUseCase,
    ) -> None:
        self._email_collector = email_collector
        self._import_pdf_use_case = import_pdf_use_case

    def execute(self) -> list[PdfImportItemResult]:
        attachments = self._email_collector.fetch_recent_pdf_attachments()
        results: list[PdfImportItemResult] = []
        for attachment in attachments:
            results.append(
                self._import_pdf_use_case.execute(
                    filename=attachment.filename, content=attachment.content
                )
            )
        return results
