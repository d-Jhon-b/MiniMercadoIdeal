from app.application.use_cases.notificacao_use_cases import (
    ListNotificacoesUseCase,
    MarkAllNotificacoesLidasUseCase,
    MarkNotificacaoLidaUseCase,
)
from app.domain.entities.notificacao import NotificacaoEntity


class NotificacaoController:
    """MVC Controller for inventory and expiry notifications."""

    def __init__(
        self,
        list_uc: ListNotificacoesUseCase,
        mark_read_uc: MarkNotificacaoLidaUseCase,
        mark_all_read_uc: MarkAllNotificacoesLidasUseCase,
    ) -> None:
        self._list_uc = list_uc
        self._mark_read_uc = mark_read_uc
        self._mark_all_read_uc = mark_all_read_uc

    def list_notifications(
        self,
        *,
        user_id: int,
        limite_baixo: int = 10,
        dias_validade: int = 3,
        incluir_lidas: bool = False,
    ) -> list[NotificacaoEntity]:
        return self._list_uc.execute(
            user_id=user_id,
            limite_baixo=limite_baixo,
            dias_validade=dias_validade,
            incluir_lidas=incluir_lidas,
        )

    def mark_as_read(self, *, user_id: int, notificacao_id: str) -> None:
        self._mark_read_uc.execute(user_id=user_id, notificacao_id=notificacao_id)

    def mark_all_as_read(
        self, *, user_id: int, limite_baixo: int = 10, dias_validade: int = 3
    ) -> int:
        return self._mark_all_read_uc.execute(
            user_id=user_id, limite_baixo=limite_baixo, dias_validade=dias_validade
        )
