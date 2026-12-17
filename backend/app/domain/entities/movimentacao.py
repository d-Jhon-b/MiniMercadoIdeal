from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import TipoMovimentacao
from app.domain.exceptions import ValidationDomainError


@dataclass
class MovimentacaoEntity:
    """Domain entity tracking inventory entries, exits, and adjustments."""

    id: int | None
    produto_id: int
    quantidade: int
    tipo: TipoMovimentacao
    data_movimentacao: datetime | None = None

    def __post_init__(self) -> None:
        if self.quantidade <= 0:
            raise ValidationDomainError("A quantidade movimentada deve ser maior que zero.")
