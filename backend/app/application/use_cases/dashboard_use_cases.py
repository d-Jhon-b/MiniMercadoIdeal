from dataclasses import dataclass

from app.domain.entities.atividade import AtividadeEntity
from app.domain.repositories.dashboard_repository import DashboardRepository


@dataclass(frozen=True)
class DashboardStatsResult:
    total_produtos: int
    produtos_baixo_estoque: int
    saida_produtos: int
    atividades_recentes: list[AtividadeEntity]


class GetDashboardStatsUseCase:
    """Aggregates real-time inventory metrics and recent activities."""

    def __init__(self, dashboard_repo: DashboardRepository) -> None:
        self._dashboard_repo = dashboard_repo

    def execute(self, *, limit: int = 100) -> DashboardStatsResult:
        return DashboardStatsResult(
            total_produtos=self._dashboard_repo.count_total_products(),
            produtos_baixo_estoque=self._dashboard_repo.count_low_stock_products(),
            saida_produtos=self._dashboard_repo.sum_product_outputs(),
            atividades_recentes=self._dashboard_repo.list_recent_activities(limit=limit),
        )
