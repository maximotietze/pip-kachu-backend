"""Creacion tabla evolucion

Revision ID: ccb261094919
Revises: c9b5ac4a157a
Create Date: 2025-10-27 21:07:58.816898

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "ccb261094919"
down_revision: Union[str, Sequence[str], None] = "c9b5ac4a157a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "evolucion",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("id_evolucion", sa.Integer, primary_key=True),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemon.pokemon_id"]),
    )


def downgrade() -> None:
    op.drop_table("evolucion")
