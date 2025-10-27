"""Agregar data a la tabla pokemons

Revision ID: 8d6d451e23fa
Revises: ee49636515de
Create Date: 2025-10-27 15:14:16.217763

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq
import os, csv


# revision identifiers, used by Alembic.
revision: str = "8d6d451e23fa"
down_revision: Union[str, Sequence[str], None] = "ee49636515de"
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
                    "pokemon_id": int(pokemon["id"]),
                    "pokemon_nombre": pokemon["identifier"],
                    "pokemon_imagen": f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{int(pokemon["id"])}.png",
                    "pokemon_altura": int(pokemon["height"]) / 10,
                    "pokemon_peso": int(pokemon["weight"]) / 10,
                }
            )

    pokemon_table = sq.table(
        "pokemon",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("pokemon_nombre", sq.Text, nullable=False),
        sq.Column("pokemon_imagen", sq.Text, nullable=False),
        sq.Column("pokemon_altura", sq.Float, nullable=False),
        sq.Column("pokemon_peso", sq.Float, nullable=False),
    )

    op.bulk_insert(pokemon_table, pokemons)


def downgrade() -> None:
    op.execute("DELETE FROM pokemon")
