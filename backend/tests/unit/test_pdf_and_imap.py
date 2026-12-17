from datetime import date
from decimal import Decimal

import pytest

from app.domain.exceptions import ValidationDomainError
from app.infrastructure.external.imap_collector import ImapEmailInvoiceCollector
from app.infrastructure.external.pdf_parser import PdfPlumberInvoiceParser


def test_pdf_parser_extracts_invoice_fields_from_text() -> None:
    sample_text = """
    Número da Nota: NF-2026-00987
    Fornecedor: Laticínios Serra Azul Ltda
    Nome do produto: Queijo Minas Artesanal
    Descrição: Queijo fresco artesanal 500g
    Quantidade: 40
    Valor Unitário: R$ 29,90
    Categoria: Laticínios
    Quantidade Mínima: 10
    Validade: 25/12/2026
    """
    extracted = PdfPlumberInvoiceParser.parse_text(filename="nf_queijo.pdf", text=sample_text)

    assert extracted.arquivo == "nf_queijo.pdf"
    assert extracted.numero_nf == "NF-2026-00987"
    assert extracted.fornecedor == "Laticínios Serra Azul Ltda"
    assert extracted.nome_produto == "Queijo Minas Artesanal"
    assert extracted.quantidade == 40
    assert extracted.preco == Decimal("29.90")
    assert extracted.categoria == "Laticínios"
    assert extracted.quantidade_minima == 10
    assert extracted.validade == date(2026, 12, 25)


def test_pdf_parser_rejects_invalid_magic_bytes_and_empty_payload() -> None:
    parser = PdfPlumberInvoiceParser(max_bytes=1024)

    with pytest.raises(ValidationDomainError):
        parser.parse_pdf_bytes(filename="vazio.pdf", content=b"")

    with pytest.raises(ValidationDomainError):
        parser.parse_pdf_bytes(filename="fake.pdf", content=b"NOT A REAL PDF FILE")

    with pytest.raises(ValidationDomainError):
        parser.parse_pdf_bytes(filename="grande.pdf", content=b"%PDF-" + b"x" * 2048)


def test_imap_filename_sanitizer_prevents_path_traversal() -> None:
    malicious = "../../windows/system32/nota_fiscal.pdf"
    sanitized = ImapEmailInvoiceCollector.sanitize_filename(malicious)

    assert ".." not in sanitized
    assert "/" not in sanitized
    assert "\\" not in sanitized
    assert sanitized == "nota_fiscal.pdf"
