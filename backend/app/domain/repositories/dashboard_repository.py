from abc import ABC, abstractmethod

from app.domain.entities.atividade import AtividadeEntity


class DashboardRepository(ABC):
    """Abstract repository port for dashboard metrics and activity audit logs."""

    @abstractmethod
    def count_total_products(self) -> int: ...

    @abstractmethod
    def count_low_stock_products(self) -> int: ...

    @abstractmethod
    def sum_product_outputs(self) -> int: ...

    @abstractmethod
    def create_activity(self, atividade: AtividadeEntity) -> AtividadeEntity: ...

    @abstractmethod
    def list_recent_activities(self, limit: int = 100) -> list[AtividadeEntity]: ...
