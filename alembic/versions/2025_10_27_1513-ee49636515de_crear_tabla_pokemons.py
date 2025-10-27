"""Crear tabla pokemons

Revision ID: ee49636515de
Revises:
Create Date: 2025-10-27 15:13:44.038083

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "ee49636515de"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pokemon",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("pokemon_nombre", sa.Text, nullable=False),
        sa.Column("pokemon_imagen", sa.Text, nullable=False),
        sa.Column("pokemon_altura", sa.Float, nullable=False),
        sa.Column("pokemon_peso", sa.Float, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("pokemon")
