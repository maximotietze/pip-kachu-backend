"""Test evolucion 2

Revision ID: 88d7aec1dec3
Revises: b5baa5c93dc4
Create Date: 2025-10-25 19:56:23.633972

"""

import os
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import os
import csv
import sqlmodel as sq

# revision identifiers, used by Alembic.
revision: str = "88d7aec1dec3"
down_revision: Union[str, Sequence[str], None] = "b5baa5c93dc4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
    pokemon_evolucion = os.path.join(ruta_repositorio, "data", "pokemon_evolutions.csv")

    with open(pokemon_evolucion, encoding="utf-8") as f:
        pokemon_evoluciones_contenido = csv.DictReader(f, delimiter=",")
        evoluciones_indice = {}
        for evolucion_por_pokemon in pokemon_evoluciones_contenido:
            pokemon_id = int(evolucion_por_pokemon["id"])
            evolucion_id = int(evolucion_por_pokemon["evolution_id"])
            formato = {"id_evolucion": evolucion_id}
            if pokemon_id not in evoluciones_indice:
                evoluciones_indice[pokemon_id] = []
            evoluciones_indice[pokemon_id].append(formato)

    evoluciones_id = []
    for indice in evoluciones_indice:
        for evolucion in evoluciones_indice[indice]:
            evoluciones_id.append(
                {
                    "pokemon_id": indice,
                    "id_evolucion": evolucion["id_evolucion"],
                }
            )

    evolucion_table = sq.table(
        "Evolucion",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("id_evolucion", sq.Integer, nullable=True),
    )

    op.bulk_insert(evolucion_table, evoluciones_id)


def downgrade() -> None:
    op.execute("DELETE FROM Evolucion")
