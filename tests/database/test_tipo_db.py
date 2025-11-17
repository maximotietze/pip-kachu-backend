import pytest
from fastapi import HTTPException
from sqlmodel import Session
from database.tipo import DBTipos
from models.tipo import Tipo
from models.tablas import Tipo as TipoTabla


@pytest.fixture
def db():
    return DBTipos()


@pytest.fixture
def tipo_normal(session: Session):
    tipo = TipoTabla(id=1, nombre="Normal")
    session.add(tipo)
    session.commit()
    return tipo


@pytest.fixture
def tipo_fuego(session: Session):
    tipo = TipoTabla(id=2, nombre="Fuego")
    session.add(tipo)
    session.commit()
    return tipo


class TestDBTipos:
    def test_lista_tipos_vacia(self, session: Session, db: DBTipos):
        resultado = db.lista_tipos(session)
        assert resultado == []

    def test_lista_tipos(self, session: Session, db: DBTipos, tipo_normal, tipo_fuego):

        resultado = db.lista_tipos(session)

        assert len(resultado) == 2
        assert resultado[0].id == 1
        assert resultado[0].nombre == "Normal"
        assert resultado[1].id == 2
        assert resultado[1].nombre == "Fuego"
