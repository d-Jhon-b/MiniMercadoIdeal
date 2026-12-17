import email
import imaplib
import logging
import re
import ssl
import uuid
from email.header import decode_header
from pathlib import PurePath

from app.application.ports.external_ports import EmailInvoiceCollectorPort, RawPdfAttachment
from app.core.config import Settings
from app.domain.exceptions import DomainError

logger = logging.getLogger(__name__)

INVOICE_TERMS_PATTERN = re.compile(
    r"\b(?:nota fiscal|nf|fatura|recibo|comprovante|invoice|bill|payment)\b",
    re.IGNORECASE,
)


class ImapEmailInvoiceCollector(EmailInvoiceCollectorPort):
    """Optional IMAP SSL collector that keeps PDF attachments in memory (no path traversal)."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @staticmethod
    def sanitize_filename(raw_filename: str | None) -> str:
        """Strip directory traversal segments and guarantee a safe .pdf name."""
        if not raw_filename:
            return f"anexo_{uuid.uuid4().hex[:8]}.pdf"
        decoded_parts = decode_header(raw_filename)
        decoded = "".join(
            part.decode(enc or "utf-8", errors="ignore") if isinstance(part, bytes) else part
            for part, enc in decoded_parts
        )
        base = PurePath(decoded.replace("\\", "/")).name
        safe = re.sub(r"[^a-zA-Z0-9._-]", "_", base)
        if not safe.lower().endswith(".pdf"):
            safe = f"{safe}.pdf"
        return safe

    def fetch_recent_pdf_attachments(self) -> list[RawPdfAttachment]:
        if not self._settings.imap_enabled:
            raise DomainError(
                "Coleta IMAP está desabilitada. Ative IMAP_ENABLED=true no ambiente "
                "ou utilize o upload direto de PDF."
            )
        if not self._settings.imap_email or not self._settings.imap_password:
            raise DomainError("Credenciais IMAP não configuradas nas variáveis de ambiente.")

        attachments: list[RawPdfAttachment] = []
        context = ssl.create_default_context()

        try:
            with imaplib.IMAP4_SSL(
                self._settings.imap_server,
                self._settings.imap_port,
                ssl_context=context,
            ) as mail:
                mail.login(self._settings.imap_email, self._settings.imap_password)
                mail.select("INBOX")
                status, data = mail.search(None, "ALL")
                if status != "OK" or not data or not data[0]:
                    return []

                email_ids = list(reversed(data[0].split()))[: self._settings.imap_max_emails]
                for email_id in email_ids:
                    fetch_status, msg_data = mail.fetch(email_id, "(RFC822)")
                    if fetch_status != "OK" or not msg_data or not isinstance(msg_data[0], tuple):
                        continue

                    msg = email.message_from_bytes(msg_data[0][1])
                    for part in msg.walk():
                        if (
                            part.get_content_maintype() == "application"
                            and part.get_content_subtype() == "pdf"
                        ):
                            raw_name = part.get_filename()
                            safe_name = self.sanitize_filename(raw_name)
                            if not INVOICE_TERMS_PATTERN.search(safe_name.replace("_", " ")):
                                continue
                            payload = part.get_payload(decode=True)
                            if payload and len(payload) <= self._settings.max_pdf_upload_bytes:
                                attachments.append(
                                    RawPdfAttachment(filename=safe_name, content=payload)
                                )
        except DomainError:
            raise
        except Exception as exc:
            logger.exception("Erro ao coletar anexos via IMAP: %s", exc)
            raise DomainError("Falha ao conectar ao servidor IMAP para coleta de notas.") from exc

        return attachments
