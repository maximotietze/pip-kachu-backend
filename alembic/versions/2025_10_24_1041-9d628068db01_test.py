"""Test

Revision ID: 9d628068db01
Revises:
Create Date: 2025-10-24 10:41:07.673886

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "9d628068db01"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "Pokemon",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("pokemon_nombre", sa.Text, nullable=False),
        sa.Column("pokemon_imagen", sa.Text, nullable=False),
        sa.Column("pokemon_altura", sa.Float, nullable=False),
        sa.Column("pokemon_peso", sa.Float, nullable=False),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("Pokemon")
