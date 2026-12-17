from datetime import timedelta

import pytest

from app.core.config import Settings
from app.core.security import JWTService, PasswordHasherService
from app.domain.enums import UserRole
from app.domain.exceptions import UnauthorizedError


def test_argon2_password_hash_and_verify() -> None:
    hasher = PasswordHasherService()
    hashed = hasher.hash_password("SenhaForte123!")

    assert hashed != "SenhaForte123!"
    assert hashed.startswith("$argon2")
    assert hasher.verify_password("SenhaForte123!", hashed) is True
    assert hasher.verify_password("SenhaErrada!", hashed) is False


def test_jwt_create_and_decode_valid_token(test_settings: Settings) -> None:
    jwt_service = JWTService(test_settings)
    token = jwt_service.create_access_token(
        user_id=42, email="admin@minimercado.com", role=UserRole.ADMIN
    )

    payload = jwt_service.decode_token(token)
    assert payload["sub"] == "42"
    assert payload["email"] == "admin@minimercado.com"
    assert payload["role"] == "admin"


def test_jwt_rejects_expired_token(test_settings: Settings) -> None:
    jwt_service = JWTService(test_settings)
    expired = jwt_service.create_access_token(
        user_id=1,
        email="expired@minimercado.com",
        role=UserRole.OPERADOR,
        expires_delta=timedelta(seconds=-5),
    )

    with pytest.raises(UnauthorizedError):
        jwt_service.decode_token(expired)


def test_jwt_rejects_tampered_token(test_settings: Settings) -> None:
    jwt_service = JWTService(test_settings)
    with pytest.raises(UnauthorizedError):
        jwt_service.decode_token("not.a.valid.jwt")
