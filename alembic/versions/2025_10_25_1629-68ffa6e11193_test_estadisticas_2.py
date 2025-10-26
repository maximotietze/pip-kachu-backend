"""Test estadisticas 2

Revision ID: 68ffa6e11193
Revises: a148f766dd17
Create Date: 2025-10-25 16:29:04.113675

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq


# revision identifiers, used by Alembic.
revision: str = "f885bb8e4274"
down_revision: Union[str, Sequence[str], None] = "a148f766dd17"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

import csv, os
from models.estadisticas import Estadistica

ATAQUE_ID = 2
DEFENSA_ID = 3
ATAQUE_ESPECIAL_ID = 4
DEFENSA_ESPECIAL_ID = 5
PUNTOS_DE_GOLPE_ID = 1
VELOCIDAD_ID = 6
ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
pokemon_estadisticas = os.path.join(ruta_repositorio, "data", "pokemon_stats.csv")


def upgrade() -> None:
    with open(pokemon_estadisticas, encoding="utf-8") as f:
        estadisticas_csv = csv.DictReader(f, delimiter=",")
        estadisticas_indice = {}
        for estadistica in estadisticas_csv:
            pokemon_id = int(estadistica["pokemon_id"])
            if estadistica["stat_id"] == str(ATAQUE_ID):
                nombre_stat = "ataque"
                stat = int(estadistica["base_stat"])
            if estadistica["stat_id"] == str(DEFENSA_ID):
                nombre_stat = "defensa"
                stat = int(estadistica["base_stat"])
            if estadistica["stat_id"] == str(ATAQUE_ESPECIAL_ID):
                nombre_stat = "ataque_especial"
                stat = int(estadistica["base_stat"])
            if estadistica["stat_id"] == str(DEFENSA_ESPECIAL_ID):
                nombre_stat = "defensa_especial"
                stat = int(estadistica["base_stat"])
            if estadistica["stat_id"] == str(PUNTOS_DE_GOLPE_ID):
                nombre_stat = "puntos_de_golpe"
                stat = int(estadistica["base_stat"])
            if estadistica["stat_id"] == str(VELOCIDAD_ID):
                nombre_stat = "velocidad"
                stat = int(estadistica["base_stat"])
            formato = {
                "ataque": None,
                "defensa": None,
                "ataque_especial": None,
                "defensa_especial": None,
                "puntos_de_golpe": None,
                "velocidad": None,
            }
            if pokemon_id not in estadisticas_indice:
                estadisticas_indice[pokemon_id] = formato
            estadisticas_indice[pokemon_id][nombre_stat] = stat

    estadisticas_lista = []
    for estadistica in estadisticas_indice:
        estadisticas_lista.append(
            {
                "pokemon_id": estadistica,
                "ataque": estadisticas_indice[estadistica]["ataque"],
                "defensa": estadisticas_indice[estadistica]["defensa"],
                "ataque_especial": estadisticas_indice[estadistica]["ataque_especial"],
                "defensa_especial": estadisticas_indice[estadistica][
                    "defensa_especial"
                ],
                "puntos_de_golpe": estadisticas_indice[estadistica]["puntos_de_golpe"],
                "velocidad": estadisticas_indice[estadistica]["velocidad"],
            }
        )

    estadistica_table = sq.table(
        "Estadistica",
        sq.Column("pokemon_id", sq.Integer, primary_key=True),
        sq.Column("ataque", sq.Integer, nullable=False),
        sq.Column("defensa", sq.Integer, nullable=False),
        sq.Column("ataque_especial", sq.Integer, nullable=False),
        sq.Column("defensa_especial", sq.Integer, nullable=False),
        sq.Column("puntos_de_golpe", sq.Integer, nullable=False),
        sq.Column("velocidad", sq.Integer, nullable=False),
    )
    op.bulk_insert(estadistica_table, estadisticas_lista)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DELETE FROM Estadistica")
