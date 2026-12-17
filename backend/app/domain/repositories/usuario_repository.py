from abc import ABC, abstractmethod

from app.domain.entities.usuario import UsuarioEntity


class UsuarioRepository(ABC):
    """Abstract repository port for user persistence."""

    @abstractmethod
    def create(self, usuario: UsuarioEntity) -> UsuarioEntity: ...

    @abstractmethod
    def get_by_id(self, user_id: int) -> UsuarioEntity | None: ...

    @abstractmethod
    def get_by_email(self, email: str) -> UsuarioEntity | None: ...

    @abstractmethod
    def list_all(self) -> list[UsuarioEntity]: ...

    @abstractmethod
    def count_all(self) -> int: ...

    @abstractmethod
    def update(self, usuario: UsuarioEntity) -> UsuarioEntity: ...

    @abstractmethod
    def delete(self, user_id: int) -> bool: ...
