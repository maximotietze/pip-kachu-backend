"""Test debilidad

Revision ID: 2b5734fc3bed
Revises: 3369014ba784
Create Date: 2025-10-26 11:09:29.475647

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "2b5734fc3bed"
down_revision: Union[str, Sequence[str], None] = "3369014ba784"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "Debilidad",
        sa.Column("tipo_id", sa.Integer, primary_key=True),
        sa.Column("tipo_debilidad_id", sa.Integer, primary_key=True),
    )


def downgrade() -> None:
    op.drop_table("Debilidad")
