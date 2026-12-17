"""Initial PostgreSQL/NeonTech schema for Mini Mercado Ideal.

Revision ID: 0001_initial_schema
Revises: None
Create Date: 2026-12-17 20:40:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("senha_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False, server_default="operador"),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_usuarios_email", "usuarios", ["email"], unique=True)

    op.create_table(
        "estoques",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("categoria", sa.String(length=50), nullable=False),
        sa.Column("quantidade", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint("quantidade >= 0", name="ck_estoques_quantidade_non_negative"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_estoques_categoria", "estoques", ["categoria"], unique=False)

    op.create_table(
        "produtos",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nome", sa.String(length=255), nullable=False),
        sa.Column("preco", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("estoque_id", sa.Integer(), nullable=False),
        sa.Column("descricao", sa.String(length=500), nullable=True),
        sa.Column("numero_nf", sa.String(length=255), nullable=True),
        sa.Column("validade", sa.Date(), nullable=False),
        sa.Column("fornecedor", sa.String(length=255), nullable=True),
        sa.Column("quantidade_minima", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "criado_em",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint("preco >= 0", name="ck_produtos_preco_non_negative"),
        sa.CheckConstraint("quantidade_minima >= 0", name="ck_produtos_qtd_min_non_negative"),
        sa.ForeignKeyConstraint(["estoque_id"], ["estoques.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("estoque_id"),
        sa.UniqueConstraint("nome"),
        sa.UniqueConstraint("numero_nf"),
    )
    op.create_index("ix_produtos_nome", "produtos", ["nome"], unique=True)
    op.create_index("ix_produtos_validade", "produtos", ["validade"], unique=False)

    op.create_table(
        "movimentacoes",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("produto_id", sa.Integer(), nullable=False),
        sa.Column("quantidade", sa.Integer(), nullable=False),
        sa.Column("tipo", sa.String(length=32), nullable=False),
        sa.Column(
            "data_movimentacao",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint("quantidade > 0", name="ck_movimentacoes_quantidade_positive"),
        sa.ForeignKeyConstraint(["produto_id"], ["produtos.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_movimentacoes_produto_id", "movimentacoes", ["produto_id"], unique=False)
    op.create_index(
        "ix_movimentacoes_tipo_data", "movimentacoes", ["tipo", "data_movimentacao"], unique=False
    )

    op.create_table(
        "atividades",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("tipo", sa.String(length=50), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("quantidade", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "data_hora",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_atividades_tipo", "atividades", ["tipo"], unique=False)
    op.create_index("ix_atividades_data_hora", "atividades", ["data_hora"], unique=False)

    op.create_table(
        "notificacoes_lidas",
        sa.Column("notificacao_id", sa.String(length=255), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column(
            "data_leitura",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("notificacao_id", "usuario_id"),
    )


def downgrade() -> None:
    op.drop_table("notificacoes_lidas")
    op.drop_index("ix_atividades_data_hora", table_name="atividades")
    op.drop_index("ix_atividades_tipo", table_name="atividades")
    op.drop_table("atividades")
    op.drop_index("ix_movimentacoes_tipo_data", table_name="movimentacoes")
    op.drop_index("ix_movimentacoes_produto_id", table_name="movimentacoes")
    op.drop_table("movimentacoes")
    op.drop_index("ix_produtos_validade", table_name="produtos")
    op.drop_index("ix_produtos_nome", table_name="produtos")
    op.drop_table("produtos")
    op.drop_index("ix_estoques_categoria", table_name="estoques")
    op.drop_table("estoques")
    op.drop_index("ix_usuarios_email", table_name="usuarios")
    op.drop_table("usuarios")
