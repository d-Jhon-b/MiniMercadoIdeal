from pydantic import BaseModel

from app.domain.entities.notificacao import NotificacaoEntity
from app.domain.enums import TipoNotificacao


class NotificacaoResponse(BaseModel):
    id: str
    titulo: str
    mensagem: str
    tipo: TipoNotificacao
    lida: bool
    produto_id: int | None = None

    @classmethod
    def from_entity(cls, entity: NotificacaoEntity) -> "NotificacaoResponse":
        return cls(
            id=entity.id,
            titulo=entity.titulo,
            mensagem=entity.mensagem,
            tipo=entity.tipo,
            lida=entity.lida,
            produto_id=entity.produto_id,
        )


class NotificacaoListResponse(BaseModel):
    total_nao_lidas: int
    notificacoes: list[NotificacaoResponse]


class MarkAllReadResponse(BaseModel):
    mensagem: str
    marcadas: int
