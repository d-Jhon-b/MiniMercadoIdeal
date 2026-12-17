from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import UserRole


@dataclass
class UsuarioEntity:
    """Domain entity representing an authenticated system user."""

    id: int | None
    email: str
    senha_hash: str
    role: UserRole = UserRole.OPERADOR
    ativo: bool = True
    criado_em: datetime | None = None
    atualizado_em: datetime | None = None

    @property
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN

    def can_manage_user(self, target_user_id: int) -> bool:
        """Admins can manage any account; operators can only manage their own."""
        return self.is_admin or self.id == target_user_id
