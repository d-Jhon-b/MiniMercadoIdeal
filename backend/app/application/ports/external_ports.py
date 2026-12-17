from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class ExtractedInvoiceProduct:
    """Structured product data extracted from a PDF invoice."""

    arquivo: str
    nome_produto: str | None
    categoria: str | None
    descricao: str | None
    quantidade: int | None
    preco: Decimal | None
    quantidade_minima: int | None
    validade: date | None
    numero_nf: str | None
    fornecedor: str | None


@dataclass(frozen=True)
class RawPdfAttachment:
    """In-memory PDF payload with sanitized filename."""

    filename: str
    content: bytes


class PdfParserPort(ABC):
    """Port for extracting product invoice data from raw PDF bytes."""

    @abstractmethod
    def parse_pdf_bytes(self, *, filename: str, content: bytes) -> ExtractedInvoiceProduct: ...


class EmailInvoiceCollectorPort(ABC):
    """Port for fetching invoice PDF attachments from an email inbox."""

    @abstractmethod
    def fetch_recent_pdf_attachments(self) -> list[RawPdfAttachment]: ...
