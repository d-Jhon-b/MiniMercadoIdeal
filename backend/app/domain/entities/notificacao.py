from dataclasses import dataclass

from app.domain.enums import TipoNotificacao


@dataclass
class NotificacaoEntity:
    """Domain entity representing a dynamic inventory/expiry alert."""

    id: str
    titulo: str
    mensagem: str
    tipo: TipoNotificacao
    lida: bool = False
    produto_id: int | None = None
