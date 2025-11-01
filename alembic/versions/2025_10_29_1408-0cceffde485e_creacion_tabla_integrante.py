"""creacion tabla Integrante

Revision ID: 0cceffde485e
Revises: 91555cb929cb
Create Date: 2025-10-29 14:08:00.178308

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0cceffde485e"
down_revision: Union[str, Sequence[str], None] = "564ea7d30cc1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "integrante",
        sa.Column("id", sa.Integer, primary_key=True, nullable=False),
        sa.Column("apodo", sa.String, nullable=False),
        sa.Column("pokemon_id", sa.Integer, nullable=False),
        sa.Column("equipo_id", sa.Integer, nullable=False),
        sa.ForeignKeyConstraint(["equipo_id"], ["equipo.equipo_id"]),
        sa.ForeignKeyConstraint(["pokemon_id"], ["pokemon.pokemon_id"]),
    )
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("integrante")
