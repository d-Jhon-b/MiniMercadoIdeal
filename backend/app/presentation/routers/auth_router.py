from fastapi import APIRouter, Depends, status

from app.controllers.auth_controller import AuthController
from app.domain.entities.usuario import UsuarioEntity
from app.presentation.dependencies import get_auth_controller, get_current_user
from app.presentation.schemas.auth_schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UsuarioPublicResponse,
)

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post(
    "/register",
    response_model=UsuarioPublicResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar novo usuário",
)
def register(
    payload: RegisterRequest,
    controller: AuthController = Depends(get_auth_controller),
) -> UsuarioPublicResponse:
    usuario = controller.register(email=payload.email, senha=payload.senha)
    return UsuarioPublicResponse.from_entity(usuario)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Autenticar usuário e gerar JWT",
)
def login(
    payload: LoginRequest,
    controller: AuthController = Depends(get_auth_controller),
) -> TokenResponse:
    result = controller.login(email=payload.email, senha=payload.senha)
    return TokenResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        usuario=UsuarioPublicResponse.from_entity(result.usuario),
    )


@router.get(
    "/me",
    response_model=UsuarioPublicResponse,
    summary="Obter perfil do usuário autenticado",
)
def get_me(
    current_user: UsuarioEntity = Depends(get_current_user),
) -> UsuarioPublicResponse:
    return UsuarioPublicResponse.from_entity(current_user)
