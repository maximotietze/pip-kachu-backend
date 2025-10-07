import pytest
from fastapi import HTTPException

from database.movimiento import DBMovimientos
from models.movimiento import MovimientoReducido, Movimiento
from models.tipo import Tipo
from models.pokemon import PokemonMovimiento

tipo_normal = Tipo(id=1, nombre="Normal")

nidoran_m = PokemonMovimiento(
    id=32,
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/32.png",
    nombre="nidoran-m",
    altura=0.5,
    peso=9.0,
)

nidorino = PokemonMovimiento(
    id=33,
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/33.png",
    nombre="nidorino",
    altura=0.9,
    peso=19.5,
)

nidorina = PokemonMovimiento(
    id=30,
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
    nombre="nidorina",
    altura=0.8,
    peso=20.0,
)

perforador = Movimiento(
    id=32,
    nombre="Perforador",
    tipo=tipo_normal,
    categoria="físico",
    potencia=0,
    precision=30,
    usos=5,
    efecto="Causes a one-hit KO.",
    pokemon_por_huevo=[nidoran_m],
    pokemon_por_nivel=[nidorino],
    pokemon_por_maquina=[nidorina],
)


@pytest.fixture
def db():
    return DBMovimientos()


class TestDBMovimientos:
    def test_lista_vacia(self, db):
        assert db.lista_movimientos_reducido() == []

    def test_cargar_y_buscar_movimiento(self, db):
        db.cargar_movimientos([perforador])
        encontrado = db.buscar_movimiento(32)

        assert encontrado == perforador

    def test_buscar_inexistente(self, db):
        db.cargar_movimientos([perforador])

        with pytest.raises(HTTPException, match="404 :Movimiento no encontrado"):
            db.buscar_movimiento(99)

    def test_lista_movimientos_reducido(self, db):
        db.cargar_movimientos([perforador])
        lista = db.lista_movimientos_reducido()

        assert len(lista) == 1
        reducido = lista[0]

        assert reducido == MovimientoReducido(
            id=32,
            nombre="Perforador",
            tipo=tipo_normal,
            categoria="físico",
            potencia=0,
            precision=30,
            usos=5,
            efecto="Causes a one-hit KO.",
        )
