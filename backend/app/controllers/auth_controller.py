from app.application.use_cases.auth_use_cases import (
    AuthTokenResult,
    LoginUseCase,
    RegisterUserUseCase,
)
from app.domain.entities.usuario import UsuarioEntity


class AuthController:
    """MVC Controller for authentication flows."""

    def __init__(
        self,
        register_use_case: RegisterUserUseCase,
        login_use_case: LoginUseCase,
    ) -> None:
        self._register_use_case = register_use_case
        self._login_use_case = login_use_case

    def register(self, *, email: str, senha: str) -> UsuarioEntity:
        return self._register_use_case.execute(email=email, senha=senha)

    def login(self, *, email: str, senha: str) -> AuthTokenResult:
        return self._login_use_case.execute(email=email, senha=senha)
