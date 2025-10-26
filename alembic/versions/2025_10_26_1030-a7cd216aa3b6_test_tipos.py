"""Test tipos

Revision ID: a7cd216aa3b6
Revises: 88d7aec1dec3
Create Date: 2025-10-26 10:30:44.677190

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a7cd216aa3b6"
down_revision: Union[str, Sequence[str], None] = "88d7aec1dec3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "Tipo",
        sa.Column("tipo_id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("Tipo")
