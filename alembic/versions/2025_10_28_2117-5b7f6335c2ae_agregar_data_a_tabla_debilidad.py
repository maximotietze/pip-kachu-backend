"""Agregar data a tabla debilidad

Revision ID: 5b7f6335c2ae
Revises: 0367be12ec85
Create Date: 2025-10-28 21:17:57.494728

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq
import csv, os

LENGUAJE_ID = 7


# revision identifiers, used by Alembic.
revision: str = "5b7f6335c2ae"
down_revision: Union[str, Sequence[str], None] = "0367be12ec85"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
tipos_nombres = os.path.join(ruta_repositorio, "data", "type_names.csv")
tipos_eficacia = os.path.join(ruta_repositorio, "data", "type_efficacy.csv")


def upgrade() -> None:
    tipos = []
    with open(tipos_nombres, encoding="utf-8") as f:
        tipos_nombres_csv = csv.DictReader(f, delimiter=",")
        for tipo in tipos_nombres_csv:
            if tipo["local_language_id"] == str(LENGUAJE_ID):
                tipo_id = int(tipo["type_id"])
                nombre = tipo["name"]
                formato = {"tipo_id": tipo_id, "nombre": nombre, "debilidades": []}
                tipos.append(formato)
    with open(tipos_eficacia, encoding="utf-8") as f:
        tipos_eficacia_csv = list(csv.DictReader(f, delimiter=","))
        for tipo in tipos:
            for eficacia in tipos_eficacia_csv:
                if (
                    str(tipo["tipo_id"]) == eficacia["target_type_id"]
                    and eficacia["damage_factor"] == "200"
                ):

                    formato = {
                        "tipo_id": tipos[int(eficacia["damage_type_id"]) - 1][
                            "tipo_id"
                        ],
                        "tipo_nombre": tipos[int(eficacia["damage_type_id"]) - 1][
                            "nombre"
                        ],
                    }
                    tipos[tipo["tipo_id"] - 1]["debilidades"].append(formato)
    tipo_debilidad = []
    for tipo in tipos:
        for debilidad in tipos[tipo["tipo_id"] - 1]["debilidades"]:
            formato = {
                "tipo_id": tipo["tipo_id"],
                "tipo_debilidad_id": debilidad["tipo_id"],
            }
            tipo_debilidad.append(formato)

    tipo_debilidad_table = sq.table(
        "debilidad",
        sq.Column("tipo_id", sq.Integer, primary_key=True),
        sq.Column("tipo_debilidad_id", sq.Integer, primary_key=True),
    )
    op.bulk_insert(tipo_debilidad_table, tipo_debilidad)


def downgrade() -> None:
    op.execute("DELETE FROM debilidad")
