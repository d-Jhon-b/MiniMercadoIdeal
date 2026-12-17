from app.core.security import PasswordHasherService
from app.domain.entities.usuario import UsuarioEntity
from app.domain.enums import UserRole
from app.domain.exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    ValidationDomainError,
)
from app.domain.repositories.usuario_repository import UsuarioRepository


class ListUsersUseCase:
    """Lists all users (restricted to ADMIN role)."""

    def __init__(self, usuario_repo: UsuarioRepository) -> None:
        self._usuario_repo = usuario_repo

    def execute(self, *, actor: UsuarioEntity) -> list[UsuarioEntity]:
        if not actor.is_admin:
            raise ForbiddenError("Apenas administradores podem listar todos os usuários.")
        return self._usuario_repo.list_all()


class UpdateUserUseCase:
    """Updates a user account enforcing ownership and RBAC rules."""

    def __init__(
        self,
        usuario_repo: UsuarioRepository,
        password_hasher: PasswordHasherService,
    ) -> None:
        self._usuario_repo = usuario_repo
        self._password_hasher = password_hasher

    def execute(
        self,
        *,
        actor: UsuarioEntity,
        target_user_id: int,
        email: str | None = None,
        senha: str | None = None,
        role: UserRole | None = None,
        ativo: bool | None = None,
    ) -> UsuarioEntity:
        if not actor.can_manage_user(target_user_id):
            raise ForbiddenError("Você não tem permissão para alterar este usuário.")

        target = self._usuario_repo.get_by_id(target_user_id)
        if target is None:
            raise NotFoundError("Usuário não encontrado.")

        if (role is not None or ativo is not None) and not actor.is_admin:
            raise ForbiddenError("Apenas administradores podem alterar perfil ou status.")

        if email is not None:
            normalized_email = email.lower().strip()
            existing = self._usuario_repo.get_by_email(normalized_email)
            if existing is not None and existing.id != target.id:
                raise ConflictError("O e-mail informado já está em uso por outro usuário.")
            target.email = normalized_email

        if senha is not None:
            if len(senha) < 8:
                raise ValidationDomainError("A senha deve conter no mínimo 8 caracteres.")
            target.senha_hash = self._password_hasher.hash_password(senha)

        if role is not None:
            target.role = role

        if ativo is not None:
            target.ativo = ativo

        return self._usuario_repo.update(target)


class DeleteUserUseCase:
    """Deletes a user account enforcing ownership and RBAC rules."""

    def __init__(self, usuario_repo: UsuarioRepository) -> None:
        self._usuario_repo = usuario_repo

    def execute(self, *, actor: UsuarioEntity, target_user_id: int) -> None:
        if not actor.can_manage_user(target_user_id):
            raise ForbiddenError("Você não tem permissão para excluir este usuário.")

        deleted = self._usuario_repo.delete(target_user_id)
        if not deleted:
            raise NotFoundError("Usuário não encontrado.")
