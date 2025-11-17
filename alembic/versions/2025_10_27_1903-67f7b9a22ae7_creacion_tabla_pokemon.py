"""Creacion tabla pokemon

Revision ID: 67f7b9a22ae7
Revises:
Create Date: 2025-10-27 19:03:37.138614

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "67f7b9a22ae7"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pokemon",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.Text, nullable=False),
        sa.Column("imagen", sa.Text, nullable=False),
        sa.Column("altura", sa.Float, nullable=False),
        sa.Column("peso", sa.Float, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("pokemon")
