"""Creacion tabla tipo

Revision ID: 70b019b82166
Revises: dffa7fd40dd9
Create Date: 2025-10-27 19:04:22.044304

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "70b019b82166"
down_revision: Union[str, Sequence[str], None] = "dffa7fd40dd9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tipo",
        sa.Column("tipo_id", sa.Integer, primary_key=True),
        sa.Column("nombre", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("tipo")
