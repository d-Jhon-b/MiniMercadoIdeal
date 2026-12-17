from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy.orm import Session

from app.application.use_cases.dashboard_use_cases import GetDashboardStatsUseCase
from app.application.use_cases.notificacao_use_cases import ListNotificacoesUseCase
from app.core.security import JWTService
from app.domain.entities.usuario import UsuarioEntity
from app.domain.exceptions import UnauthorizedError
from app.infrastructure.database.session import get_db_session
from app.infrastructure.realtime.connection_manager import realtime_manager
from app.infrastructure.repositories.dashboard_repository_impl import (
    SQLAlchemyDashboardRepository,
)
from app.infrastructure.repositories.notificacao_repository_impl import (
    SQLAlchemyNotificacaoRepository,
)
from app.infrastructure.repositories.produto_repository_impl import SQLAlchemyProdutoRepository
from app.infrastructure.repositories.usuario_repository_impl import SQLAlchemyUsuarioRepository
from app.presentation.schemas.dashboard_schemas import DashboardStatsResponse
from app.presentation.schemas.notificacao_schemas import NotificacaoResponse

router = APIRouter(tags=["WebSockets"])


def _authenticate_websocket(
    websocket: WebSocket, token: str | None, session: Session
) -> UsuarioEntity | None:
    if not token:
        return None
    jwt_service = JWTService(websocket.app.state.settings)
    try:
        payload = jwt_service.decode_token(token)
        user_id = int(payload["sub"])
    except (UnauthorizedError, KeyError, ValueError, TypeError):
        return None
    usuario = SQLAlchemyUsuarioRepository(session).get_by_id(user_id)
    if usuario is None or not usuario.ativo:
        return None
    return usuario


@router.websocket("/ws/dashboard")
async def websocket_dashboard(
    websocket: WebSocket,
    token: str | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> None:
    usuario = _authenticate_websocket(websocket, token, session)
    if usuario is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await realtime_manager.connect("dashboard", websocket)
    try:
        stats_uc = GetDashboardStatsUseCase(SQLAlchemyDashboardRepository(session))
        initial = DashboardStatsResponse.from_result(stats_uc.execute()).model_dump(mode="json")
        await websocket.send_json({"type": "DASHBOARD_STATS_UPDATE", "data": initial})

        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_json({"type": "PONG"})
    except WebSocketDisconnect:
        realtime_manager.disconnect("dashboard", websocket)


@router.websocket("/ws/notifications")
async def websocket_notifications(
    websocket: WebSocket,
    token: str | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> None:
    usuario = _authenticate_websocket(websocket, token, session)
    if usuario is None or usuario.id is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await realtime_manager.connect("notifications", websocket)
    try:
        notif_uc = ListNotificacoesUseCase(
            SQLAlchemyProdutoRepository(session),
            SQLAlchemyNotificacaoRepository(session),
        )
        items = notif_uc.execute(user_id=usuario.id)
        await websocket.send_json(
            {
                "type": "NOTIFICATION_STATS_UPDATE",
                "unreadCount": len(items),
                "notifications": [
                    NotificacaoResponse.from_entity(item).model_dump(mode="json") for item in items
                ],
            }
        )

        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_json({"type": "PONG"})
    except WebSocketDisconnect:
        realtime_manager.disconnect("notifications", websocket)
