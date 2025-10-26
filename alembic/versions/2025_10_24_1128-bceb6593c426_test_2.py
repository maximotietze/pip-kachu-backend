"""Test 2

Revision ID: bceb6593c426
Revises: 9d628068db01
Create Date: 2025-10-24 11:28:27.285260

"""

from typing import Sequence, Union

from alembic import op
import os
import csv
import sqlmodel as sq
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "bceb6593c426"
down_revision: Union[str, Sequence[str], None] = "9d628068db01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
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
        "Pokemon",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("pokemon_nombre", sq.Text, nullable=False),
        sq.Column("pokemon_imagen", sq.Text, nullable=False),
        sq.Column("pokemon_altura", sq.Float, nullable=False),
        sq.Column("pokemon_peso", sq.Float, nullable=False),
    )

    op.bulk_insert(pokemon_table, pokemons)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DELETE FROM Pokemon")
