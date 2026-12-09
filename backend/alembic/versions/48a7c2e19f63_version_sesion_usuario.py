"""Permitir la revocación persistente de sesiones de usuario.

Revision ID: 48a7c2e19f63
Revises: 6ff364ae9656
"""

import sqlalchemy as sa
from alembic import op


revision = "48a7c2e19f63"
down_revision = "6ff364ae9656"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "usuarios",
        sa.Column("version_sesion", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )
    op.execute("UPDATE usuarios SET version_sesion = 1 WHERE NOT activo")


def downgrade() -> None:
    op.drop_column("usuarios", "version_sesion")
