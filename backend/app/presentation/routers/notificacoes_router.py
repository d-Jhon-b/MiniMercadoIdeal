from fastapi import APIRouter, Depends, Query

from app.controllers.notificacao_controller import NotificacaoController
from app.domain.entities.usuario import UsuarioEntity
from app.presentation.dependencies import get_current_user, get_notificacao_controller
from app.presentation.schemas.auth_schemas import MessageResponse
from app.presentation.schemas.notificacao_schemas import (
    MarkAllReadResponse,
    NotificacaoListResponse,
    NotificacaoResponse,
)

router = APIRouter(prefix="/notificacoes", tags=["Notificações"])


@router.get("", response_model=NotificacaoListResponse, summary="Listar notificações de estoque")
def list_notificacoes(
    limite_baixo: int = Query(default=10, ge=0),
    dias_validade: int = Query(default=3, ge=0),
    incluir_lidas: bool = Query(default=False),
    current_user: UsuarioEntity = Depends(get_current_user),
    controller: NotificacaoController = Depends(get_notificacao_controller),
) -> NotificacaoListResponse:
    if current_user.id is None:
        return NotificacaoListResponse(total_nao_lidas=0, notificacoes=[])
    items = controller.list_notifications(
        user_id=current_user.id,
        limite_baixo=limite_baixo,
        dias_validade=dias_validade,
        incluir_lidas=incluir_lidas,
    )
    nao_lidas = sum(1 for item in items if not item.lida)
    return NotificacaoListResponse(
        total_nao_lidas=nao_lidas,
        notificacoes=[NotificacaoResponse.from_entity(item) for item in items],
    )


@router.post(
    "/{notificacao_id}/lida",
    response_model=MessageResponse,
    summary="Marcar uma notificação como lida",
)
def mark_notificacao_lida(
    notificacao_id: str,
    current_user: UsuarioEntity = Depends(get_current_user),
    controller: NotificacaoController = Depends(get_notificacao_controller),
) -> MessageResponse:
    if current_user.id is not None:
        controller.mark_as_read(user_id=current_user.id, notificacao_id=notificacao_id)
    return MessageResponse(mensagem="Notificação marcada como lida.")


@router.post(
    "/marcar-todas-lidas",
    response_model=MarkAllReadResponse,
    summary="Marcar todas as notificações pendentes como lidas",
)
def mark_all_notificacoes_lidas(
    limite_baixo: int = Query(default=10, ge=0),
    dias_validade: int = Query(default=3, ge=0),
    current_user: UsuarioEntity = Depends(get_current_user),
    controller: NotificacaoController = Depends(get_notificacao_controller),
) -> MarkAllReadResponse:
    marcadas = 0
    if current_user.id is not None:
        marcadas = controller.mark_all_as_read(
            user_id=current_user.id,
            limite_baixo=limite_baixo,
            dias_validade=dias_validade,
        )
    return MarkAllReadResponse(
        mensagem="Todas as notificações pendentes foram marcadas como lidas.",
        marcadas=marcadas,
    )
