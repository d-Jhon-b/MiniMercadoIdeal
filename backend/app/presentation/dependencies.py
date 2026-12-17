from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.application.use_cases.auth_use_cases import LoginUseCase, RegisterUserUseCase
from app.application.use_cases.usuario_use_cases import (
    DeleteUserUseCase,
    ListUsersUseCase,
    UpdateUserUseCase,
)
from app.controllers.auth_controller import AuthController
from app.controllers.usuario_controller import UsuarioController
from app.core.config import Settings
from app.core.security import JWTService, PasswordHasherService
from app.domain.entities.usuario import UsuarioEntity
from app.domain.exceptions import ForbiddenError, UnauthorizedError
from app.infrastructure.database.session import get_db_session
from app.infrastructure.repositories.usuario_repository_impl import SQLAlchemyUsuarioRepository

bearer_scheme = HTTPBearer(auto_error=False)
_password_hasher = PasswordHasherService()


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_password_hasher() -> PasswordHasherService:
    return _password_hasher


def get_jwt_service(settings: Settings = Depends(get_app_settings)) -> JWTService:
    return JWTService(settings)


def get_usuario_repository(
    session: Session = Depends(get_db_session),
) -> SQLAlchemyUsuarioRepository:
    return SQLAlchemyUsuarioRepository(session)


def get_auth_controller(
    usuario_repo: SQLAlchemyUsuarioRepository = Depends(get_usuario_repository),
    password_hasher: PasswordHasherService = Depends(get_password_hasher),
    jwt_service: JWTService = Depends(get_jwt_service),
) -> AuthController:
    return AuthController(
        register_use_case=RegisterUserUseCase(usuario_repo, password_hasher),
        login_use_case=LoginUseCase(usuario_repo, password_hasher, jwt_service),
    )


def get_usuario_controller(
    usuario_repo: SQLAlchemyUsuarioRepository = Depends(get_usuario_repository),
    password_hasher: PasswordHasherService = Depends(get_password_hasher),
) -> UsuarioController:
    return UsuarioController(
        list_use_case=ListUsersUseCase(usuario_repo),
        update_use_case=UpdateUserUseCase(usuario_repo, password_hasher),
        delete_use_case=DeleteUserUseCase(usuario_repo),
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    jwt_service: JWTService = Depends(get_jwt_service),
    usuario_repo: SQLAlchemyUsuarioRepository = Depends(get_usuario_repository),
) -> UsuarioEntity:
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Credenciais de autenticação não fornecidas.")

    payload = jwt_service.decode_token(credentials.credentials)
    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError, TypeError) as exc:
        raise UnauthorizedError("Token malformado.") from exc

    usuario = usuario_repo.get_by_id(user_id)
    if usuario is None or not usuario.ativo:
        raise UnauthorizedError("Usuário inativo ou inexistente.")
    return usuario


def require_admin(current_user: UsuarioEntity = Depends(get_current_user)) -> UsuarioEntity:
    if not current_user.is_admin:
        raise ForbiddenError("Acesso restrito a administradores.")
    return current_user
