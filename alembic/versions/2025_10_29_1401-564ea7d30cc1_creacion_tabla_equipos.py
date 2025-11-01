"""creacion tabla equipos

Revision ID: 564ea7d30cc1
Revises: 5b7f6335c2ae
Create Date: 2025-10-29 14:01:59.792819

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "564ea7d30cc1"
down_revision: Union[str, Sequence[str], None] = "5b7f6335c2ae"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "equipo",
        sa.Column("equipo_id", sa.Integer, primary_key=True, nullable=False),
        sa.Column("nombre", sa.String, nullable=False),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("equipo")
