"""Test tabla PokemonMovimiento crear

Revision ID: 40b35eeae1f9
Revises: 96dce5921470
Create Date: 2025-10-26 15:52:54.229469

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "40b35eeae1f9"
down_revision: Union[str, Sequence[str], None] = "96dce5921470"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "PokemonMovimiento",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("move_id", sa.Integer, primary_key=True),
        sa.Column("method_id", sa.Integer, primary_key=True),
    )


def downgrade() -> None:
    op.drop_table("PokemonMovimiento")
