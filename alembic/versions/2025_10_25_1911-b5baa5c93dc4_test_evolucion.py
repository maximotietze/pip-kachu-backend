"""Test evolucion

Revision ID: b5baa5c93dc4
Revises: f885bb8e4274
Create Date: 2025-10-25 19:11:18.734776

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b5baa5c93dc4"
down_revision: Union[str, Sequence[str], None] = "f885bb8e4274"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "Evolucion",
        sa.Column("pokemon_id", sa.Integer, primary_key=True),
        sa.Column("id_evolucion", sa.Integer, primary_key=True),
    )


def downgrade() -> None:
    op.drop_table("Evolucion")
