"""Test tabla PokemonTipo

Revision ID: 348953bf4eb3
Revises: 51918eae6b36
Create Date: 2025-10-26 14:55:56.376855

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "348953bf4eb3"
down_revision: Union[str, Sequence[str], None] = "51918eae6b36"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "PokemonTipo",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("tipo_id", sa.Integer, primary_key=True),
        sa.ForeignKeyConstraint(
            ["pokemon_id"], ["Pokemon.pokemon_id"], name="fk_pokemon_tipo"
        ),
        sa.ForeignKeyConstraint(["tipo_id"], ["Tipo.tipo_id"], name="fk_tipo"),
    )


def downgrade() -> None:
    op.drop_table("PokemonTipo")
