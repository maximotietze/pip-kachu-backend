"""Test tabla PokemonTipo agregar

Revision ID: 8bb74dc8033b
Revises: 348953bf4eb3
Create Date: 2025-10-26 15:03:00.020009

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq
import os, csv


# revision identifiers, used by Alembic.
revision: str = "8bb74dc8033b"
down_revision: Union[str, Sequence[str], None] = "348953bf4eb3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
pokemon_tipos = os.path.join(ruta_repositorio, "data", "pokemon_types.csv")

pokemon_lista = []


def upgrade() -> None:
    with open(pokemon_tipos, encoding="utf-8") as f:
        pokemon_tipos_csv = csv.DictReader(f, delimiter=",")
        for linea in pokemon_tipos_csv:
            formato = {
                "pokemon_id": int(linea["pokemon_id"]),
                "tipo_id": int(linea["type_id"]),
            }
            pokemon_lista.append(formato)

    pokemon_tipo_tabla = sq.table(
        "PokemonTipo",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("tipo_id", sq.Integer, primary_key=True),
    )

    op.bulk_insert(pokemon_tipo_tabla, pokemon_lista)


def downgrade() -> None:
    """Downgrade schema."""
    pass
