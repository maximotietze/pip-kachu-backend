"""Creacion tabla estadisticas

Revision ID: 40391a554f62
Revises: 2ae26fdd7fb1
Create Date: 2025-10-27 19:39:19.266491

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "40391a554f62"
down_revision: Union[str, Sequence[str], None] = "2ae26fdd7fb1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "estadistica",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("ataque", sa.Integer, nullable=False),
        sa.Column("defensa", sa.Integer, nullable=False),
        sa.Column("ataque_especial", sa.Integer, nullable=False),
        sa.Column("defensa_especial", sa.Integer, nullable=False),
        sa.Column("puntos_de_golpe", sa.Integer, nullable=False),
        sa.Column("velocidad", sa.Integer, nullable=False),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemon.pokemon_id"]),
    )


def downgrade() -> None:
    op.drop_table("estadistica")
