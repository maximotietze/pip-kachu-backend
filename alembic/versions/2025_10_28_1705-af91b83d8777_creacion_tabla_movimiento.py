"""Creacion tabla movimiento

Revision ID: af91b83d8777
Revises: 644a99233d7f
Create Date: 2025-10-28 17:05:03.509526

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "af91b83d8777"
down_revision: Union[str, Sequence[str], None] = "644a99233d7f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "movimiento",
        sa.Column("move_id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.Integer, nullable=False),
        sa.Column("tipo_id", sa.Integer, nullable=False),
        sa.Column("categoria", sa.Integer, nullable=False),
        sa.Column("potencia", sa.Integer, nullable=False),
        sa.Column("precision", sa.Integer, nullable=False),
        sa.Column("usos", sa.Integer, nullable=False),
        sa.Column("efecto", sa.Integer, nullable=False),
        sa.ForeignKeyConstraint(
            ["tipo_id"],
            ["tipo.tipo_id"],
        ),
    )


def downgrade() -> None:
    op.drop_table("movimiento")
