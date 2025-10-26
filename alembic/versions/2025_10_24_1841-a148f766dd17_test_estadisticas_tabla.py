"""Test estadisticas tabla

Revision ID: a148f766dd17
Revises: bceb6593c426
Create Date: 2025-10-24 18:41:49.940945

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a148f766dd17"
down_revision: Union[str, Sequence[str], None] = "bceb6593c426"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "Estadistica",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("ataque", sa.Integer, nullable=False),
        sa.Column("defensa", sa.Integer, nullable=False),
        sa.Column("ataque_especial", sa.Integer, nullable=False),
        sa.Column("defensa_especial", sa.Integer, nullable=False),
        sa.Column("puntos_de_golpe", sa.Integer, nullable=False),
        sa.Column("velocidad", sa.Integer, nullable=False),
        sa.ForeignKeyConstraint(
            ["pokemon_id"], ["Pokemon.pokemon_id"], name="fk_estadisticas_pokemon"
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("Estadistica")
