from datetime import datetime

from pydantic import BaseModel

from app.application.use_cases.dashboard_use_cases import DashboardStatsResult
from app.domain.entities.atividade import AtividadeEntity
from app.domain.enums import TipoAtividade


class AtividadeResponse(BaseModel):
    id: int
    tipo: TipoAtividade
    descricao: str
    quantidade: int
    data_hora: datetime | None = None

    @classmethod
    def from_entity(cls, entity: AtividadeEntity) -> "AtividadeResponse":
        if entity.id is None:
            raise ValueError("Atividade sem ID persistido.")
        return cls(
            id=entity.id,
            tipo=entity.tipo,
            descricao=entity.descricao,
            quantidade=entity.quantidade,
            data_hora=entity.data_hora,
        )


class DashboardStatsResponse(BaseModel):
    total_produtos: int
    produtos_baixo_estoque: int
    saida_produtos: int
    atividades_recentes: list[AtividadeResponse]

    @classmethod
    def from_result(cls, result: DashboardStatsResult) -> "DashboardStatsResponse":
        return cls(
            total_produtos=result.total_produtos,
            produtos_baixo_estoque=result.produtos_baixo_estoque,
            saida_produtos=result.saida_produtos,
            atividades_recentes=[
                AtividadeResponse.from_entity(a) for a in result.atividades_recentes
            ],
        )
