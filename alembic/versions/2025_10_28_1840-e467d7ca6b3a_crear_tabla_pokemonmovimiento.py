"""Crear tabla pokemonmovimiento

Revision ID: e467d7ca6b3a
Revises: b6629622dc8a
Create Date: 2025-10-28 18:40:55.404917

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "e467d7ca6b3a"
down_revision: Union[str, Sequence[str], None] = "b6629622dc8a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pokemonmovimiento",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("move_id", sa.Integer, primary_key=True),
        sa.Column("method_id", sa.Integer, primary_key=True),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemon.pokemon_id"]),
        sa.ForeignKeyConstraint(["move_id"], ["movimiento.move_id"]),
    )


def downgrade() -> None:
    op.drop_table("pokemonmovimiento")
