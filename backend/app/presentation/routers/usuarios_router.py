from fastapi import APIRouter, Depends

from app.controllers.usuario_controller import UsuarioController
from app.domain.entities.usuario import UsuarioEntity
from app.presentation.dependencies import (
    get_current_user,
    get_usuario_controller,
    require_admin,
)
from app.presentation.schemas.auth_schemas import (
    MessageResponse,
    UsuarioPublicResponse,
    UsuarioUpdateRequest,
)

router = APIRouter(prefix="/usuarios", tags=["Usuários"])


@router.get(
    "",
    response_model=list[UsuarioPublicResponse],
    summary="Listar usuários (somente Admin)",
)
def list_usuarios(
    admin_user: UsuarioEntity = Depends(require_admin),
    controller: UsuarioController = Depends(get_usuario_controller),
) -> list[UsuarioPublicResponse]:
    usuarios = controller.list_users(actor=admin_user)
    return [UsuarioPublicResponse.from_entity(u) for u in usuarios]


@router.put(
    "/{user_id}",
    response_model=UsuarioPublicResponse,
    summary="Atualizar usuário (própria conta ou Admin)",
)
def update_usuario(
    user_id: int,
    payload: UsuarioUpdateRequest,
    current_user: UsuarioEntity = Depends(get_current_user),
    controller: UsuarioController = Depends(get_usuario_controller),
) -> UsuarioPublicResponse:
    updated = controller.update_user(
        actor=current_user,
        target_user_id=user_id,
        email=payload.email,
        senha=payload.senha,
        role=payload.role,
        ativo=payload.ativo,
    )
    return UsuarioPublicResponse.from_entity(updated)


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    summary="Excluir usuário (própria conta ou Admin)",
)
def delete_usuario(
    user_id: int,
    current_user: UsuarioEntity = Depends(get_current_user),
    controller: UsuarioController = Depends(get_usuario_controller),
) -> MessageResponse:
    controller.delete_user(actor=current_user, target_user_id=user_id)
    return MessageResponse(mensagem=f"Usuário com ID {user_id} excluído com sucesso.")
