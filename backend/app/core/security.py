from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from jwt import InvalidTokenError
from pwdlib import PasswordHash

from app.core.config import Settings
from app.domain.enums import UserRole
from app.domain.exceptions import UnauthorizedError


class PasswordHasherService:
    """OOP wrapper around Argon2id password hashing (via pwdlib)."""

    def __init__(self) -> None:
        self._hasher = PasswordHash.recommended()

    def hash_password(self, plain_password: str) -> str:
        return self._hasher.hash(plain_password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return self._hasher.verify(plain_password, hashed_password)


class JWTService:
    """OOP service for signing and verifying JWT access tokens with PyJWT."""

    def __init__(self, settings: Settings) -> None:
        self._secret_key = settings.secret_key
        self._algorithm = settings.jwt_algorithm
        self._expire_minutes = settings.jwt_access_token_expire_minutes

    def create_access_token(
        self,
        *,
        user_id: int,
        email: str,
        role: UserRole,
        expires_delta: timedelta | None = None,
    ) -> str:
        now = datetime.now(UTC)
        expire = now + (expires_delta or timedelta(minutes=self._expire_minutes))
        payload: dict[str, Any] = {
            "sub": str(user_id),
            "email": email,
            "role": role.value,
            "iat": now,
            "exp": expire,
        }
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

    def decode_token(self, token: str) -> dict[str, Any]:
        try:
            payload = jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
                options={"require": ["sub", "email", "role", "exp"]},
            )
            return dict(payload)
        except InvalidTokenError as exc:
            raise UnauthorizedError("Token inválido ou expirado.") from exc
