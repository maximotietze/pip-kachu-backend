import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database.movimiento import DBMovimientos
from models.tablas import (
    Movimiento as MovimientoTabla,
    Tipo,
    Pokemon as PokemonTabla,
    PokemonMovimiento,
    PokemonTipo,
)
from models.movimiento import FiltroMovimiento


@pytest.fixture
def db():
    return DBMovimientos()


@pytest.fixture
def tipo_normal():
    return Tipo(id=1, nombre="Normal")


@pytest.fixture
def tipo_veneno():
    return Tipo(id=4, nombre="Veneno")


@pytest.fixture
def tipo_fuego():
    return Tipo(id=10, nombre="Fuego")


@pytest.fixture
def movimiento_arañazo(tipo_normal):
    return MovimientoTabla(
        id=10,
        nombre="Arañazo",
        tipo_id=tipo_normal.id,
        categoria="físico",
        potencia=40,
        precision=100,
        usos=35,
        efecto="Inflicts regular damage with no additional effect.",
    )


@pytest.fixture
def movimiento_ascuas(tipo_fuego):
    return MovimientoTabla(
        id=52,
        nombre="Ascuas",
        tipo_id=tipo_fuego.id,
        categoria="especial",
        potencia=40,
        precision=100,
        usos=25,
        efecto="Has a 10% chance to burn the target.",
    )


@pytest.fixture
def movimiento_placaje(tipo_normal):
    return MovimientoTabla(
        id=33,
        nombre="Placaje",
        tipo_id=tipo_normal.id,
        categoria="físico",
        potencia=40,
        precision=100,
        usos=35,
        efecto="Inflicts regular damage with no additional effect.",
    )


@pytest.fixture
def nidorina():
    return PokemonTabla(
        id=30,
        nombre="nidorina",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
        altura=0.8,
        peso=20.0,
    )


@pytest.fixture
def pikachu():
    return PokemonTabla(
        id=25,
        nombre="pikachu",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png",
        altura=0.4,
        peso=6.0,
    )


@pytest.fixture
def bulbasaur():
    return PokemonTabla(
        id=1,
        nombre="bulbasaur",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/1.png",
        altura=0.7,
        peso=6.9,
    )


@pytest.fixture
def nidorina_tipo(tipo_veneno):
    return PokemonTipo(pokemon_id=30, tipo_id_1=tipo_veneno.id, tipo_id_2=None)


@pytest.fixture
def pikachu_tipo(tipo_normal):
    return PokemonTipo(pokemon_id=25, tipo_id_1=tipo_normal.id, tipo_id_2=None)


@pytest.fixture
def bulbasaur_tipo(tipo_veneno):
    return PokemonTipo(pokemon_id=1, tipo_id_1=tipo_veneno.id, tipo_id_2=None)


@pytest.fixture
def nidorina_movimiento_nivel():
    return PokemonMovimiento(pokemon_id=30, move_id=10, method_id=1)


@pytest.fixture
def pikachu_movimiento_huevo():
    return PokemonMovimiento(pokemon_id=25, move_id=10, method_id=2)


@pytest.fixture
def bulbasaur_movimiento_maquina():
    return PokemonMovimiento(pokemon_id=1, move_id=10, method_id=4)


class TestDBMovimientos:
    def test_lista_vacia(self, session: Session, db: DBMovimientos):
        assert (
            db.lista_movimientos(session, filtros=FiltroMovimiento(limit=50, offset=0))
            == []
        )

    def test_cargar_y_listar(
        self, session: Session, db: DBMovimientos, tipo_normal, movimiento_arañazo
    ):
        session.add(tipo_normal)
        session.add(movimiento_arañazo)
        session.commit()

        lista = db.lista_movimientos(
            session, filtros=FiltroMovimiento(limit=50, offset=0)
        )
        assert len(lista) == 1
        assert lista[0].nombre == "Arañazo"
        assert lista[0].id == 10
        assert lista[0].tipo.nombre == "Normal"
        assert lista[0].categoria == "físico"
        assert lista[0].potencia == 40

    def test_buscar_valido(
        self,
        session: Session,
        db: DBMovimientos,
        tipo_normal,
        tipo_veneno,
        nidorina,
        pikachu,
        bulbasaur,
        nidorina_tipo,
        pikachu_tipo,
        bulbasaur_tipo,
        movimiento_arañazo,
        nidorina_movimiento_nivel,
        pikachu_movimiento_huevo,
        bulbasaur_movimiento_maquina,
    ):
        session.add(tipo_normal)
        session.add(tipo_veneno)
        session.commit()

        session.add(nidorina)
        session.add(pikachu)
        session.add(bulbasaur)
        session.commit()

        session.add(nidorina_tipo)
        session.add(pikachu_tipo)
        session.add(bulbasaur_tipo)
        session.commit()

        session.add(movimiento_arañazo)
        session.commit()

        session.add(nidorina_movimiento_nivel)
        session.add(pikachu_movimiento_huevo)
        session.add(bulbasaur_movimiento_maquina)
        session.commit()

        encontrado = db.buscar_movimiento(session, 10)

        assert encontrado.id == 10
        assert encontrado.nombre == "Arañazo"
        assert encontrado.categoria == "físico"
        assert encontrado.potencia == 40
        assert encontrado.precision == 100
        assert encontrado.usos == 35

        assert encontrado.tipo.nombre == "Normal"

        assert len(encontrado.pokemon_por_nivel) == 1
        assert encontrado.pokemon_por_nivel[0].id == 30
        assert encontrado.pokemon_por_nivel[0].nombre == "nidorina"

        assert len(encontrado.pokemon_por_huevo) == 1
        assert encontrado.pokemon_por_huevo[0].id == 25
        assert encontrado.pokemon_por_huevo[0].nombre == "pikachu"

        assert len(encontrado.pokemon_por_maquina) == 1
        assert encontrado.pokemon_por_maquina[0].id == 1
        assert encontrado.pokemon_por_maquina[0].nombre == "bulbasaur"

    def test_buscar_no_existente(self, session: Session, db: DBMovimientos):
        with pytest.raises(HTTPException, match="Movimiento no encontrado"):
            db.buscar_movimiento(session, 999)

    def test_filtrar_por_tipo(
        self,
        session: Session,
        db: DBMovimientos,
        tipo_normal,
        tipo_fuego,
        movimiento_arañazo,
        movimiento_ascuas,
    ):
        session.add(tipo_normal)
        session.add(tipo_fuego)
        session.add(movimiento_arañazo)
        session.add(movimiento_ascuas)
        session.commit()

        filtro_tipo = FiltroMovimiento(
            tipo=1, limit=50, offset=0
        )  # No es neccesario limit y offset ,pero los agrego para cumplir con el modelo
        filtrados = db.filtrar_movimientos(session, filtro_tipo)

        assert len(filtrados) == 1
        assert filtrados[0].id == 10
        assert filtrados[0].nombre == "Arañazo"
        assert filtrados[0].tipo.nombre == "Normal"

    def test_filtrar_por_nombre_parcial(
        self,
        session: Session,
        db: DBMovimientos,
        tipo_normal,
        movimiento_arañazo,
        movimiento_placaje,
    ):
        session.add(tipo_normal)
        session.add(movimiento_arañazo)
        session.add(movimiento_placaje)
        session.commit()

        filtro_nombre = FiltroMovimiento(nombre_parcial="Ara", limit=50, offset=0)
        filtrados = db.filtrar_movimientos(session, filtro_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].nombre == "Arañazo"

    def test_filtrar_por_tipo_y_nombre(
        self,
        session: Session,
        db: DBMovimientos,
        tipo_normal,
        tipo_fuego,
        movimiento_arañazo,
        movimiento_ascuas,
    ):
        session.add(tipo_normal)
        session.add(tipo_fuego)
        session.add(movimiento_arañazo)
        session.add(movimiento_ascuas)
        session.commit()

        filtro_tipo_y_nombre = FiltroMovimiento(
            tipo=1, nombre_parcial="Ara", limit=50, offset=0
        )
        filtrados = db.filtrar_movimientos(session, filtro_tipo_y_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].id == 10
        assert filtrados[0].nombre == "Arañazo"

    def test_filtrar_no_encontrado(
        self, session: Session, db: DBMovimientos, tipo_normal, movimiento_arañazo
    ):
        session.add(tipo_normal)
        session.add(movimiento_arañazo)
        session.commit()

        filtro_no_encontrado = FiltroMovimiento(
            tipo=99, nombre_parcial="zz", limit=50, offset=0
        )
        with pytest.raises(HTTPException, match="No se encontraron movimientos"):
            db.filtrar_movimientos(session, filtro_no_encontrado)
