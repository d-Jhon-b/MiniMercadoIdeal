from app.application.use_cases.dashboard_use_cases import (
    DashboardStatsResult,
    GetDashboardStatsUseCase,
)


class DashboardController:
    """MVC Controller for dashboard statistics and activity feeds."""

    def __init__(self, get_stats_uc: GetDashboardStatsUseCase) -> None:
        self._get_stats_uc = get_stats_uc

    def get_stats(self, *, limit: int = 100) -> DashboardStatsResult:
        return self._get_stats_uc.execute(limit=limit)
