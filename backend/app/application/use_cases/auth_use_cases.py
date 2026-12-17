from dataclasses import dataclass

from app.core.security import JWTService, PasswordHasherService
from app.domain.entities.usuario import UsuarioEntity
from app.domain.enums import UserRole
from app.domain.exceptions import ConflictError, UnauthorizedError, ValidationDomainError
from app.domain.repositories.usuario_repository import UsuarioRepository


@dataclass(frozen=True)
class AuthTokenResult:
    access_token: str
    token_type: str
    usuario: UsuarioEntity


class RegisterUserUseCase:
    """Registers a new user with Argon2 password hashing.

    Rule RN01: The very first user created in an empty database is automatically
    promoted to ADMIN; subsequent self-registered users receive OPERADOR.
    """

    def __init__(
        self,
        usuario_repo: UsuarioRepository,
        password_hasher: PasswordHasherService,
    ) -> None:
        self._usuario_repo = usuario_repo
        self._password_hasher = password_hasher

    def execute(self, *, email: str, senha: str) -> UsuarioEntity:
        normalized_email = email.lower().strip()
        if len(senha) < 8:
            raise ValidationDomainError("A senha deve conter no mínimo 8 caracteres.")

        if self._usuario_repo.get_by_email(normalized_email) is not None:
            raise ConflictError("E-mail já cadastrado no sistema.")

        is_first_user = self._usuario_repo.count_all() == 0
        role = UserRole.ADMIN if is_first_user else UserRole.OPERADOR
        senha_hash = self._password_hasher.hash_password(senha)

        novo_usuario = UsuarioEntity(
            id=None,
            email=normalized_email,
            senha_hash=senha_hash,
            role=role,
            ativo=True,
        )
        return self._usuario_repo.create(novo_usuario)


class LoginUseCase:
    """Authenticates user credentials and issues a signed JWT access token."""

    def __init__(
        self,
        usuario_repo: UsuarioRepository,
        password_hasher: PasswordHasherService,
        jwt_service: JWTService,
    ) -> None:
        self._usuario_repo = usuario_repo
        self._password_hasher = password_hasher
        self._jwt_service = jwt_service

    def execute(self, *, email: str, senha: str) -> AuthTokenResult:
        usuario = self._usuario_repo.get_by_email(email.lower().strip())
        if usuario is None or not usuario.ativo:
            raise UnauthorizedError("Credenciais inválidas.")

        if not self._password_hasher.verify_password(senha, usuario.senha_hash):
            raise UnauthorizedError("Credenciais inválidas.")

        if usuario.id is None:
            raise UnauthorizedError("Usuário inválido.")

        token = self._jwt_service.create_access_token(
            user_id=usuario.id,
            email=usuario.email,
            role=usuario.role,
        )
        return AuthTokenResult(
            access_token=token,
            token_type="bearer",  # noqa: S106
            usuario=usuario,
        )
