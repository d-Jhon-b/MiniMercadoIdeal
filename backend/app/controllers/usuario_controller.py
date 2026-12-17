from app.application.use_cases.usuario_use_cases import (
    DeleteUserUseCase,
    ListUsersUseCase,
    UpdateUserUseCase,
)
from app.domain.entities.usuario import UsuarioEntity
from app.domain.enums import UserRole


class UsuarioController:
    """MVC Controller for user management endpoints."""

    def __init__(
        self,
        list_use_case: ListUsersUseCase,
        update_use_case: UpdateUserUseCase,
        delete_use_case: DeleteUserUseCase,
    ) -> None:
        self._list_use_case = list_use_case
        self._update_use_case = update_use_case
        self._delete_use_case = delete_use_case

    def list_users(self, *, actor: UsuarioEntity) -> list[UsuarioEntity]:
        return self._list_use_case.execute(actor=actor)

    def update_user(
        self,
        *,
        actor: UsuarioEntity,
        target_user_id: int,
        email: str | None = None,
        senha: str | None = None,
        role: UserRole | None = None,
        ativo: bool | None = None,
    ) -> UsuarioEntity:
        return self._update_use_case.execute(
            actor=actor,
            target_user_id=target_user_id,
            email=email,
            senha=senha,
            role=role,
            ativo=ativo,
        )

    def delete_user(self, *, actor: UsuarioEntity, target_user_id: int) -> None:
        self._delete_use_case.execute(actor=actor, target_user_id=target_user_id)
