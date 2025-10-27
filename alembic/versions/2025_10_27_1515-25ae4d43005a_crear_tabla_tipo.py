"""Crear tabla Tipo

Revision ID: 25ae4d43005a
Revises: 8d6d451e23fa
Create Date: 2025-10-27 15:15:07.076984

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "25ae4d43005a"
down_revision: Union[str, Sequence[str], None] = "8d6d451e23fa"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tipo",
        sa.Column("tipo_id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("tipo")
