"""Registrar la carga inicial de demostración.

Revision ID: bc902b4ec7ab
Revises: 21d37ef2485c
"""

import sqlalchemy as sa
from alembic import op


revision = "bc902b4ec7ab"
down_revision = "21d37ef2485c"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "cargas_demo",
        sa.Column("clave", sa.String(), primary_key=True),
    )


def downgrade() -> None:
    op.drop_table("cargas_demo")
