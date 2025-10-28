"""Crear tabla pokemontipo

Revision ID: cd05450456d6
Revises: 53f060870118
Create Date: 2025-10-27 19:05:38.617793

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "cd05450456d6"
down_revision: Union[str, Sequence[str], None] = "53f060870118"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pokemontipo",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("tipo_id_1", sa.Integer, nullable=False),
        sa.Column("tipo_id_2", sa.Integer, nullable=True),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemon.pokemon_id"]),
        sa.ForeignKeyConstraint(["tipo_id_1"], ["tipo.tipo_id"]),
        sa.ForeignKeyConstraint(["tipo_id_2"], ["tipo.tipo_id"]),
    )


def downgrade() -> None:
    op.drop_table("pokemontipo")
