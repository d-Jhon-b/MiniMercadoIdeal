from abc import ABC, abstractmethod


class NotificacaoRepository(ABC):
    """Abstract repository port for read-state persistence of notifications."""

    @abstractmethod
    def get_read_ids_for_user(self, user_id: int) -> set[str]: ...

    @abstractmethod
    def mark_as_read(self, user_id: int, notificacao_id: str) -> None: ...

    @abstractmethod
    def mark_many_as_read(self, user_id: int, notificacao_ids: list[str]) -> int: ...

    @abstractmethod
    def cleanup_older_than(self, days: int = 30) -> int: ...
