"""Test tabla movimiento agregar

Revision ID: 96dce5921470
Revises: c0ae7aa2c783
Create Date: 2025-10-26 15:36:53.602616

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import os, csv
import sqlmodel as sq

LENGUAJE_ID = 7

# revision identifiers, used by Alembic.
revision: str = "96dce5921470"
down_revision: Union[str, Sequence[str], None] = "c0ae7aa2c783"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
movimientos_ruta = os.path.join(ruta_repositorio, "data", "moves.csv")
movimientos_nombres_ruta = os.path.join(ruta_repositorio, "data", "move_names.csv")
tipos_nombres_ruta = os.path.join(ruta_repositorio, "data", "type_names.csv")
move_damage_class_prose_ruta = os.path.join(
    ruta_repositorio, "data", "move_damage_class_prose.csv"
)
move_effect_prose_ruta = os.path.join(ruta_repositorio, "data", "move_effect_prose.csv")


def upgrade() -> None:
    tipos = []
    with open(tipos_nombres_ruta, encoding="utf-8") as f:
        tipos_nombres_csv = csv.DictReader(f, delimiter=",")
        for tipo in tipos_nombres_csv:
            if tipo["local_language_id"] == str(LENGUAJE_ID):
                tipo_id = int(tipo["type_id"])
                nombre = tipo["name"]
                formato = {"tipo_id": tipo_id, "nombre": nombre, "debilidades": []}
                tipos.append(formato)
    movimientos_nombres = []
    with open(movimientos_nombres_ruta, encoding="utf-8") as f:
        movimientos_nombres_csv = csv.DictReader(f, delimiter=",")
        for movimiento in movimientos_nombres_csv:
            if movimiento["local_language_id"] == str(LENGUAJE_ID):
                formato = {
                    "move_id": int(movimiento["move_id"]),
                    "move_name": movimiento["name"],
                }
                movimientos_nombres.append(formato)

    movimientos = []
    with open(movimientos_ruta, encoding="utf-8") as f1:
        movimientos_csv = csv.DictReader(f1, delimiter=",")
        for movimiento in movimientos_csv:
            movimiento_id = int(movimiento["id"])
            for nombre in movimientos_nombres:
                if nombre["move_id"] == movimiento_id:
                    movimiento_nombre = nombre["move_name"]

            movimiento_tipo = int(movimiento["type_id"])

            damage_class_id = movimiento["damage_class_id"]

            if movimiento["power"] == "":
                movimiento_poder = 0
            else:
                movimiento_poder = int(movimiento["power"])
            if movimiento["accuracy"] == "":
                movimiento_precision = 0
            else:
                movimiento_precision = int(movimiento["accuracy"])
            if movimiento["pp"] == "":
                movimiento_pp = 0
            else:
                movimiento_pp = int(movimiento["pp"])

            efecto_id = movimiento["effect_id"]
            with open(move_damage_class_prose_ruta, encoding="utf-8") as f1:
                move_damage_class_prose_csv = csv.DictReader(f1, delimiter=",")
                for damage_class in move_damage_class_prose_csv:
                    if (
                        damage_class["local_language_id"] == str(LENGUAJE_ID)
                        and damage_class["move_damage_class_id"] == damage_class_id
                    ):
                        movimiento_categoria = damage_class["name"]
            with open(move_effect_prose_ruta, encoding="utf-8") as f2:
                move_effect_prose_csv = csv.DictReader(f2, delimiter=",")
                for efecto in move_effect_prose_csv:
                    if efecto["move_effect_id"] == efecto_id:
                        movimiento_efecto = efecto["short_effect"]
            formato = {
                "move_id": movimiento_id,
                "nombre": movimiento_nombre,
                "tipo_id": movimiento_tipo,
                "categoria": movimiento_categoria,
                "potencia": movimiento_poder,
                "precision": movimiento_precision,
                "usos": movimiento_pp,
                "efecto": movimiento_efecto,
            }
            movimientos.append(formato)
    movimiento_table = sq.table(
        "Movimiento",
        sq.Column("move_id", sq.Integer, primary_key=True),
        sq.Column("nombre", sq.Text, nullable=False),
        sq.Column("tipo_id", sq.Integer, nullable=False),
        sq.Column("categoria", sq.Text, nullable=False),
        sq.Column("potencia", sq.Integer, nullable=False),
        sq.Column("precision", sq.Integer, nullable=False),
        sq.Column("usos", sq.Integer, nullable=False),
        sq.Column("efecto", sq.Text, nullable=False),
    )
    op.bulk_insert(movimiento_table, movimientos)


def downgrade() -> None:
    op.execute("DELETE FROM Movimiento")
    pass
