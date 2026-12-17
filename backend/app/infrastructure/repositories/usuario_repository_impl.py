from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.entities.usuario import UsuarioEntity
from app.domain.enums import UserRole
from app.domain.repositories.usuario_repository import UsuarioRepository
from app.infrastructure.database.models import UsuarioORM


class SQLAlchemyUsuarioRepository(UsuarioRepository):
    """Concrete SQLAlchemy 2.0 implementation of UsuarioRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _to_entity(model: UsuarioORM) -> UsuarioEntity:
        return UsuarioEntity(
            id=model.id,
            email=model.email,
            senha_hash=model.senha_hash,
            role=UserRole(model.role),
            ativo=model.ativo,
            criado_em=model.criado_em,
            atualizado_em=model.atualizado_em,
        )

    def create(self, usuario: UsuarioEntity) -> UsuarioEntity:
        model = UsuarioORM(
            email=usuario.email.lower().strip(),
            senha_hash=usuario.senha_hash,
            role=usuario.role.value,
            ativo=usuario.ativo,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def get_by_id(self, user_id: int) -> UsuarioEntity | None:
        model = self._session.get(UsuarioORM, user_id)
        return self._to_entity(model) if model else None

    def get_by_email(self, email: str) -> UsuarioEntity | None:
        stmt = select(UsuarioORM).where(UsuarioORM.email == email.lower().strip())
        model = self._session.scalar(stmt)
        return self._to_entity(model) if model else None

    def list_all(self) -> list[UsuarioEntity]:
        stmt = select(UsuarioORM).order_by(UsuarioORM.id.asc())
        models = self._session.scalars(stmt).all()
        return [self._to_entity(m) for m in models]

    def count_all(self) -> int:
        stmt = select(func.count(UsuarioORM.id))
        return int(self._session.scalar(stmt) or 0)

    def update(self, usuario: UsuarioEntity) -> UsuarioEntity:
        model = self._session.get(UsuarioORM, usuario.id)
        if model is None:
            raise ValueError("Usuário não encontrado para atualização.")
        model.email = usuario.email.lower().strip()
        model.senha_hash = usuario.senha_hash
        model.role = usuario.role.value
        model.ativo = usuario.ativo
        self._session.commit()
        self._session.refresh(model)
        return self._to_entity(model)

    def delete(self, user_id: int) -> bool:
        model = self._session.get(UsuarioORM, user_id)
        if model is None:
            return False
        self._session.delete(model)
        self._session.commit()
        return True
