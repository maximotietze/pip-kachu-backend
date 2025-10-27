"""Agregar data a tabla pokemontipo

Revision ID: 2ae26fdd7fb1
Revises: cd05450456d6
Create Date: 2025-10-27 19:06:18.214441

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import os, csv
import sqlmodel as sq


# revision identifiers, used by Alembic.
revision: str = "2ae26fdd7fb1"
down_revision: Union[str, Sequence[str], None] = "cd05450456d6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
pokemon_tipos = os.path.join(ruta_repositorio, "data", "pokemon_types.csv")


def upgrade() -> None:
    with open(pokemon_tipos, encoding="utf-8") as f:
        pokemon_tipos_csv = csv.DictReader(f, delimiter=",")
        pokemon_indice = {}
        for linea in pokemon_tipos_csv:
            pokemon_id = int(linea["pokemon_id"])
            formato = {
                "tipo_id": int(linea["type_id"]),
            }
            if pokemon_id not in pokemon_indice:
                pokemon_indice[pokemon_id] = []
            pokemon_indice[pokemon_id].append(formato)

    pokemon_lista = []
    for pokemon in pokemon_indice:
        try:
            formato = {
                "pokemon_id": pokemon,
                "tipo_id_1": pokemon_indice[pokemon][0]["tipo_id"],
                "tipo_id_2": pokemon_indice[pokemon][1]["tipo_id"],
            }
        except:
            formato = {
                "pokemon_id": pokemon,
                "tipo_id_1": pokemon_indice[pokemon][0]["tipo_id"],
                "tipo_id_2": None,
            }
        pokemon_lista.append(formato)

    pokemontipo_table = sq.table(
        "pokemontipo",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("tipo_id_1", sq.Integer, nullable=False),
        sq.Column("tipo_id_2", sq.Integer, nullable=True),
    )

    op.bulk_insert(pokemontipo_table, pokemon_lista)


def downgrade() -> None:
    op.execute("DELETE FROM pokemontipo")
