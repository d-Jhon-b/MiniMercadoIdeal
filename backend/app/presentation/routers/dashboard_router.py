from fastapi import APIRouter, Depends, Query

from app.controllers.dashboard_controller import DashboardController
from app.domain.entities.usuario import UsuarioEntity
from app.presentation.dependencies import get_current_user, get_dashboard_controller
from app.presentation.schemas.dashboard_schemas import DashboardStatsResponse

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/stats",
    response_model=DashboardStatsResponse,
    summary="Estatísticas consolidadas e atividades recentes",
)
def get_dashboard_stats(
    limit: int = Query(default=100, ge=1, le=500),
    _current_user: UsuarioEntity = Depends(get_current_user),
    controller: DashboardController = Depends(get_dashboard_controller),
) -> DashboardStatsResponse:
    result = controller.get_stats(limit=limit)
    return DashboardStatsResponse.from_result(result)
