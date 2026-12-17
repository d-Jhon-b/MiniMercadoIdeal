from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.domain.entities.usuario import UsuarioEntity
from app.domain.enums import UserRole


class UsuarioPublicResponse(BaseModel):
    """Public user DTO — NEVER exposes senha_hash."""

    id: int
    email: EmailStr
    role: UserRole
    ativo: bool
    criado_em: datetime | None = None
    atualizado_em: datetime | None = None

    @classmethod
    def from_entity(cls, entity: UsuarioEntity) -> "UsuarioPublicResponse":
        if entity.id is None:
            raise ValueError("Entidade de usuário sem ID persistido.")
        return cls(
            id=entity.id,
            email=entity.email,
            role=entity.role,
            ativo=entity.ativo,
            criado_em=entity.criado_em,
            atualizado_em=entity.atualizado_em,
        )


class RegisterRequest(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105
    usuario: UsuarioPublicResponse


class UsuarioUpdateRequest(BaseModel):
    email: EmailStr | None = None
    senha: str | None = Field(default=None, min_length=8, max_length=128)
    role: UserRole | None = None
    ativo: bool | None = None


class MessageResponse(BaseModel):
    mensagem: str
