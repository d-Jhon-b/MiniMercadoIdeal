from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base


class UsuarioORM(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="operador")
    ativo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    notificacoes_lidas: Mapped[list["NotificacaoLidaORM"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan",
    )


class EstoqueORM(Base):
    __tablename__ = "estoques"
    __table_args__ = (
        CheckConstraint("quantidade >= 0", name="ck_estoques_quantidade_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    categoria: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    produto: Mapped["ProdutoORM | None"] = relationship(
        back_populates="estoque",
        uselist=False,
    )


class ProdutoORM(Base):
    __tablename__ = "produtos"
    __table_args__ = (
        CheckConstraint("preco >= 0", name="ck_produtos_preco_non_negative"),
        CheckConstraint("quantidade_minima >= 0", name="ck_produtos_qtd_min_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    estoque_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("estoques.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    descricao: Mapped[str | None] = mapped_column(String(500), nullable=True)
    numero_nf: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    validade: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    fornecedor: Mapped[str | None] = mapped_column(String(255), nullable=True)
    quantidade_minima: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    estoque: Mapped[EstoqueORM] = relationship(
        back_populates="produto",
        cascade="all, delete",
        single_parent=True,
    )
    movimentacoes: Mapped[list["MovimentacaoORM"]] = relationship(
        back_populates="produto",
        cascade="all, delete-orphan",
    )


class MovimentacaoORM(Base):
    __tablename__ = "movimentacoes"
    __table_args__ = (
        CheckConstraint("quantidade > 0", name="ck_movimentacoes_quantidade_positive"),
        Index("ix_movimentacoes_tipo_data", "tipo", "data_movimentacao"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    produto_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("produtos.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False)
    tipo: Mapped[str] = mapped_column(String(32), nullable=False)
    data_movimentacao: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    produto: Mapped[ProdutoORM] = relationship(back_populates="movimentacoes")


class AtividadeORM(Base):
    __tablename__ = "atividades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tipo: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    descricao: Mapped[str] = mapped_column(Text, nullable=False)
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    data_hora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )


class NotificacaoLidaORM(Base):
    __tablename__ = "notificacoes_lidas"

    notificacao_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        primary_key=True,
    )
    data_leitura: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    usuario: Mapped[UsuarioORM] = relationship(back_populates="notificacoes_lidas")
