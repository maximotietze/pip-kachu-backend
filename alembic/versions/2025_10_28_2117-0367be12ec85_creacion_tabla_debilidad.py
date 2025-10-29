"""Creacion tabla debilidad

Revision ID: 0367be12ec85
Revises: a45434961dbc
Create Date: 2025-10-28 21:17:20.518554

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0367be12ec85"
down_revision: Union[str, Sequence[str], None] = "a45434961dbc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "debilidad",
        sa.Column("tipo_id", sa.Integer, primary_key=True),
        sa.Column("tipo_debilidad_id", sa.Integer, primary_key=True),
        sa.ForeignKeyConstraint(["tipo_id"], ["tipo.tipo_id"]),
        sa.ForeignKeyConstraint(["tipo_debilidad_id"], ["tipo.tipo_id"]),
    )


def downgrade() -> None:
    op.drop_table("debilidad")
