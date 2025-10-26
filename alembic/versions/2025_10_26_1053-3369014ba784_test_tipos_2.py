"""Test tipos 2

Revision ID: 3369014ba784
Revises: a7cd216aa3b6
Create Date: 2025-10-26 10:53:42.715933

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel as sq
import os, csv
from models.tipo import Tipo

# revision identifiers, used by Alembic.
revision: str = "3369014ba784"
down_revision: Union[str, Sequence[str], None] = "a7cd216aa3b6"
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
        "Tipo",
        sq.Column("tipo_id", sq.Integer, primary_key=True),
        sq.Column("nombre", sq.Text, nullable=False),
    )
    op.bulk_insert(tipo_table, tipos)


def downgrade() -> None:
    op.execute("DELETE FROM Tipo")
    pass
