"""creacion tabla IntegranteMovimiento

Revision ID: 61ee7e91dc19
Revises: 0cceffde485e
Create Date: 2025-10-29 17:29:17.369159

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "61ee7e91dc19"
down_revision: Union[str, Sequence[str], None] = "0cceffde485e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "integrantemovimiento",
        sa.Column("id_movimiento", sa.Integer, nullable=False),
        sa.Column("id_integrante", sa.Integer, nullable=False),
        sa.ForeignKeyConstraint(["id_movimiento"], ["movimiento.move_id"]),
        sa.ForeignKeyConstraint(["id_integrante"], ["integrante.id"]),
        sa.PrimaryKeyConstraint("id_integrante", "id_movimiento"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("integrantemovimiento")
