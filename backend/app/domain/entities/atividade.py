from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import TipoAtividade


@dataclass
class AtividadeEntity:
    """Domain entity representing an audit log event shown on the dashboard."""

    id: int | None
    tipo: TipoAtividade
    descricao: str
    quantidade: int = 0
    data_hora: datetime | None = None
