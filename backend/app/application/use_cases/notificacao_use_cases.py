from datetime import date

from app.domain.entities.notificacao import NotificacaoEntity
from app.domain.enums import TipoNotificacao
from app.domain.repositories.notificacao_repository import NotificacaoRepository
from app.domain.repositories.produto_repository import ProdutoRepository


class ListNotificacoesUseCase:
    """Computes low-stock and near-expiry alerts merged with user read-state."""

    def __init__(
        self,
        produto_repo: ProdutoRepository,
        notificacao_repo: NotificacaoRepository,
    ) -> None:
        self._produto_repo = produto_repo
        self._notificacao_repo = notificacao_repo

    def execute(
        self,
        *,
        user_id: int,
        limite_baixo: int = 10,
        dias_validade: int = 3,
        incluir_lidas: bool = False,
        reference_date: date | None = None,
    ) -> list[NotificacaoEntity]:
        lidas = self._notificacao_repo.get_read_ids_for_user(user_id)
        notificacoes: list[NotificacaoEntity] = []

        for produto in self._produto_repo.list_expiring_soon(
            dias_alerta=dias_validade, reference_date=reference_date
        ):
            notif_id = f"validade_{produto.id}"
            ja_lida = notif_id in lidas
            if ja_lida and not incluir_lidas:
                continue
            dias = produto.days_until_expiry(reference_date)
            notificacoes.append(
                NotificacaoEntity(
                    id=notif_id,
                    titulo="Validade Próxima",
                    mensagem=(
                        f"Produto '{produto.nome}' vence em {dias} dia(s) "
                        f"({produto.validade.strftime('%d/%m/%Y')})."
                    ),
                    tipo=TipoNotificacao.VALIDADE,
                    lida=ja_lida,
                    produto_id=produto.id,
                )
            )

        for produto in self._produto_repo.list_low_stock(limite_minimo=limite_baixo):
            notif_id = f"estoque_{produto.id}"
            ja_lida = notif_id in lidas
            if ja_lida and not incluir_lidas:
                continue
            notificacoes.append(
                NotificacaoEntity(
                    id=notif_id,
                    titulo="Estoque Baixo",
                    mensagem=(
                        f"Produto '{produto.nome}' está com estoque baixo "
                        f"({produto.estoque.quantidade} unidades)."
                    ),
                    tipo=TipoNotificacao.BAIXO_ESTOQUE,
                    lida=ja_lida,
                    produto_id=produto.id,
                )
            )

        return notificacoes


class MarkNotificacaoLidaUseCase:
    def __init__(self, notificacao_repo: NotificacaoRepository) -> None:
        self._notificacao_repo = notificacao_repo

    def execute(self, *, user_id: int, notificacao_id: str) -> None:
        self._notificacao_repo.mark_as_read(user_id=user_id, notificacao_id=notificacao_id)


class MarkAllNotificacoesLidasUseCase:
    def __init__(
        self,
        list_use_case: ListNotificacoesUseCase,
        notificacao_repo: NotificacaoRepository,
    ) -> None:
        self._list_use_case = list_use_case
        self._notificacao_repo = notificacao_repo

    def execute(self, *, user_id: int, limite_baixo: int = 10, dias_validade: int = 3) -> int:
        pendentes = self._list_use_case.execute(
            user_id=user_id,
            limite_baixo=limite_baixo,
            dias_validade=dias_validade,
            incluir_lidas=False,
        )
        return self._notificacao_repo.mark_many_as_read(
            user_id=user_id, notificacao_ids=[n.id for n in pendentes]
        )
