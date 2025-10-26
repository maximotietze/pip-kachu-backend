"""Test agregar pokemonmovimiento

Revision ID: d3c6276ef557
Revises: 40b35eeae1f9
Create Date: 2025-10-26 16:48:06.293100

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq
import os, csv


# revision identifiers, used by Alembic.
revision: str = "d3c6276ef557"
down_revision: Union[str, Sequence[str], None] = "40b35eeae1f9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
tipos_nombres = os.path.join(ruta_repositorio, "data", "type_names.csv")
tipos_eficacia = os.path.join(ruta_repositorio, "data", "type_efficacy.csv")
pokemon_movimientos = os.path.join(ruta_repositorio, "data", "pokemon_moves.csv")


def upgrade() -> None:
    pokemon_movimiento_lista = []
    no_repetidos = set()
    with open(pokemon_movimientos, encoding="utf-8") as f:
        pokemon_movimientos_csv = csv.DictReader(f, delimiter=",")
        for pokemon in pokemon_movimientos_csv:
            if (
                int(pokemon["pokemon_move_method_id"]) == 2
                or int(pokemon["pokemon_move_method_id"]) == 4
                or int(pokemon["pokemon_move_method_id"]) == 1
            ):
                pokemon_id = int(pokemon["pokemon_id"])
                movimiento_id = int(pokemon["move_id"])
                pokemon_movimiento_metodo = int(pokemon["pokemon_move_method_id"])
                formato = {
                    "pokemon_id": pokemon_id,
                    "move_id": movimiento_id,
                    "method_id": pokemon_movimiento_metodo,
                }
                posible_repetido = (
                    pokemon_id,
                    movimiento_id,
                    pokemon_movimiento_metodo,
                )
                if posible_repetido not in no_repetidos:
                    no_repetidos.add(posible_repetido)
                    pokemon_movimiento_lista.append(formato)

    pokemon_movimiento_table = sq.table(
        "PokemonMovimiento",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("move_id", sq.Integer, primary_key=True),
        sq.Column("method_id", sq.Integer, primary_key=True),
    )

    op.bulk_insert(pokemon_movimiento_table, pokemon_movimiento_lista)


def downgrade() -> None:
    op.execute("DELETE FROM PokemonMovimiento")
