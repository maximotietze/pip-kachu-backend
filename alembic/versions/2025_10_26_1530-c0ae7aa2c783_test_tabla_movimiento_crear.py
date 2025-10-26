"""Test tabla movimiento crear

Revision ID: c0ae7aa2c783
Revises: 8bb74dc8033b
Create Date: 2025-10-26 15:30:52.623289

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c0ae7aa2c783"
down_revision: Union[str, Sequence[str], None] = "8bb74dc8033b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "Movimiento",
        sa.Column("move_id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.Integer, nullable=False),
        sa.Column("tipo_id", sa.Integer, nullable=False),
        sa.Column("categoria", sa.Integer, nullable=False),
        sa.Column("potencia", sa.Integer, nullable=False),
        sa.Column("precision", sa.Integer, nullable=False),
        sa.Column("usos", sa.Integer, nullable=False),
        sa.Column("efecto", sa.Integer, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("Movimiento")
