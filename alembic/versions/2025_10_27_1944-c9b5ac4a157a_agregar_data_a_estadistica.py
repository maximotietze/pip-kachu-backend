"""Agregar data a estadistica

Revision ID: c9b5ac4a157a
Revises: 40391a554f62
Create Date: 2025-10-27 19:44:54.489463

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq
import os, csv

# revision identifiers, used by Alembic.
revision: str = "c9b5ac4a157a"
down_revision: Union[str, Sequence[str], None] = "40391a554f62"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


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
    for pokemon in estadisticas_indice:
        estadisticas_lista.append(
            {
                "pokemon_id": pokemon,
                "ataque": estadisticas_indice[pokemon]["ataque"],
                "defensa": estadisticas_indice[pokemon]["defensa"],
                "ataque_especial": estadisticas_indice[pokemon]["ataque_especial"],
                "defensa_especial": estadisticas_indice[pokemon]["defensa_especial"],
                "puntos_de_golpe": estadisticas_indice[pokemon]["puntos_de_golpe"],
                "velocidad": estadisticas_indice[pokemon]["velocidad"],
            }
        )

    estadistica_table = sq.table(
        "estadistica",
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
    op.execute("DELETE FROM estadistica")
