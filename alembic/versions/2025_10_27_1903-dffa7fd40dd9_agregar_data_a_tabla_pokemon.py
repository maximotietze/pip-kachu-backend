"""Agregar data a tabla pokemon

Revision ID: dffa7fd40dd9
Revises: 67f7b9a22ae7
Create Date: 2025-10-27 19:03:48.566674

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import os, csv
import sqlmodel as sq


# revision identifiers, used by Alembic.
revision: str = "dffa7fd40dd9"
down_revision: Union[str, Sequence[str], None] = "67f7b9a22ae7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
    pokemon = os.path.join(ruta_repositorio, "data", "pokemon.csv")
    pokemons = []
    with open(pokemon, encoding="utf-8") as f:
        pokemons_csv = csv.DictReader(f, delimiter=",")
        for pokemon in pokemons_csv:
            pokemons.append(
                {
                    "id": int(pokemon["id"]),
                    "nombre": pokemon["identifier"],
                    "imagen": f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{int(pokemon["id"])}.png",
                    "altura": int(pokemon["height"]) / 10,
                    "peso": int(pokemon["weight"]) / 10,
                }
            )

    pokemon_table = sq.table(
        "pokemon",
        sq.Column("id", sq.Integer, primary_key=True),
        sq.Column("nombre", sq.Text, nullable=False),
        sq.Column("imagen", sq.Text, nullable=False),
        sq.Column("altura", sq.Float, nullable=False),
        sq.Column("peso", sq.Float, nullable=False),
    )

    op.bulk_insert(pokemon_table, pokemons)


def downgrade() -> None:
    op.execute("DELETE FROM pokemon")
