"""Agregar data a la tabla Tipo

Revision ID: 7e31aed64fd5
Revises: 25ae4d43005a
Create Date: 2025-10-27 15:16:03.926889

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq
import os, csv

# revision identifiers, used by Alembic.
revision: str = "7e31aed64fd5"
down_revision: Union[str, Sequence[str], None] = "25ae4d43005a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


LENGUAJE_ID = 7
ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
tipos_nombres = os.path.join(ruta_repositorio, "data", "type_names.csv")


def upgrade() -> None:
    tipos = []
    with open(tipos_nombres, encoding="utf-8") as f:
        tipos_nombres_csv = csv.DictReader(f, delimiter=",")
        tipos = []
        for tipo in tipos_nombres_csv:
            if tipo["local_language_id"] == str(LENGUAJE_ID):
                tipo_id = int(tipo["type_id"])
                nombre = tipo["name"]
                formato = {"tipo_id": tipo_id, "nombre": nombre}
                tipos.append(formato)

    tipo_table = sq.table(
        "tipo",
        sq.Column("tipo_id", sq.Integer, primary_key=True),
        sq.Column("nombre", sq.Text, nullable=False),
    )
    op.bulk_insert(tipo_table, tipos)


def downgrade() -> None:
    op.execute("DELETE FROM tipo")
    pass
