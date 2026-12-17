import io
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import PurePath

import pdfplumber

from app.application.ports.external_ports import ExtractedInvoiceProduct, PdfParserPort
from app.domain.exceptions import ValidationDomainError


class PdfPlumberInvoiceParser(PdfParserPort):
    """Extracts structured product invoice data from PDF bytes entirely in memory."""

    def __init__(self, max_bytes: int = 5 * 1024 * 1024) -> None:
        self._max_bytes = max_bytes

    def parse_pdf_bytes(self, *, filename: str, content: bytes) -> ExtractedInvoiceProduct:
        safe_name = PurePath(filename).name or "nota.pdf"
        if not content:
            raise ValidationDomainError("O arquivo PDF enviado está vazio.")
        if len(content) > self._max_bytes:
            raise ValidationDomainError("O arquivo PDF excede o tamanho máximo permitido (5 MB).")
        if not content.startswith(b"%PDF-"):
            raise ValidationDomainError("Arquivo inválido: assinatura PDF não reconhecida.")

        text_parts: list[str] = []
        try:
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages:
                    text_parts.append(page.extract_text() or "")
        except Exception as exc:
            raise ValidationDomainError(f"Não foi possível ler o PDF '{safe_name}'.") from exc

        return self.parse_text(filename=safe_name, text="\n".join(text_parts))

    @classmethod
    def parse_text(cls, *, filename: str, text: str) -> ExtractedInvoiceProduct:
        return ExtractedInvoiceProduct(
            arquivo=PurePath(filename).name or "nota.pdf",
            numero_nf=cls._extract(r"Número da Nota:\s*(.*?)(?:\n|\r|$)", text),
            fornecedor=cls._extract(r"(?:Emitente|Fornecedor):\s*(.*?)(?:\n|\r|$)", text),
            nome_produto=cls._extract(r"(?:Nome do produto|Produto):\s*(.*?)(?:\n|\r|$)", text),
            descricao=cls._extract(r"Descrição:\s*(.*?)(?:\n|\r|$)", text),
            quantidade=cls._parse_int(cls._extract(r"Quantidade:\s*(\d+)(?:\n|\r|$)", text)),
            preco=cls._parse_decimal(
                cls._extract(
                    r"(?:Valor Unitário|Preço):\s*(?:R\$|\$)?\s*([\d.,]+)(?:\n|\r|$)", text
                )
            ),
            categoria=cls._extract(r"Categoria:\s*(.*?)(?:\n|\r|$)", text),
            quantidade_minima=cls._parse_int(
                cls._extract(r"Quantidade Mínima:\s*(\d+)(?:\n|\r|$)", text)
            ),
            validade=cls._parse_date(
                cls._extract(r"Validade:\s*(\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})(?:\n|\r|$)", text)
            ),
        )

    @staticmethod
    def _extract(pattern: str, text: str) -> str | None:
        match = re.search(pattern, text, re.IGNORECASE)
        if not match:
            return None
        value = match.group(1).strip()
        return value or None

    @staticmethod
    def _parse_int(raw: str | None) -> int | None:
        if raw is None or not raw.isdigit():
            return None
        return int(raw)

    @staticmethod
    def _parse_decimal(raw: str | None) -> Decimal | None:
        if raw is None:
            return None
        cleaned = raw.replace("R$", "").strip()
        if "," in cleaned and "." in cleaned:
            cleaned = cleaned.replace(".", "").replace(",", ".")
        elif "," in cleaned:
            cleaned = cleaned.replace(",", ".")
        try:
            return Decimal(cleaned)
        except InvalidOperation:
            return None

    @staticmethod
    def _parse_date(raw: str | None) -> date | None:
        if raw is None:
            return None
        for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(raw, fmt).date()
            except ValueError:
                continue
        return None
