import pytest

from database.movimiento import DBMovimientos

from models.movimiento import Movimiento, PokemonMovimiento
from models.tipo import Tipo

from fastapi import HTTPException
from sqlmodel import Session


# Tipos de prueba
tipo_normal = Tipo(id=1, nombre="Normal")
tipo_lucha = Tipo(id=2, nombre="Lucha")

# Pokémon de prueba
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

# Movimientos de prueba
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

puño_cometido = Movimiento(
    id=33,
    nombre="Puño Cometido",
    tipo=tipo_lucha,
    categoria="físico",
    potencia=40,
    precision=100,
    usos=35,
    efecto="Regular damage with no additional effect.",
    pokemon_por_huevo=[],
    pokemon_por_nivel=[],
    pokemon_por_maquina=[],
)


@pytest.fixture
def db():
    return DBMovimientos()


class TestDBMovimientos:
    def test_lista_vacia(self, session: Session, db: DBMovimientos):
        assert db.lista_movimientos_reducido(session) == []

    def test_cargar_y_buscar_movimiento(self, session: Session, db: DBMovimientos):
        db.cargar_movimientos(session, [perforador])
        mov = db.buscar_movimiento(session, 32)
        assert mov.nombre == "Perforador"
        assert mov.efecto == "Causes a one-hit KO."

    def test_buscar_inexistente(self, session: Session, db: DBMovimientos):
        db.cargar_movimientos(session, [perforador])
        with pytest.raises(HTTPException, match="Movimiento no encontrado"):
            db.buscar_movimiento(session, 99)

    def test_lista_movimientos_reducido(self, session: Session, db: DBMovimientos):
        db.cargar_movimientos(session, [perforador])
        lista = db.lista_movimientos_reducido(session)
        assert len(lista) == 1
        reducido = lista[0]
        assert reducido.id == 32
        assert reducido.nombre == "Perforador"
        assert reducido.tipo == tipo_normal
        assert reducido.categoria == "físico"
        assert reducido.potencia == 0
        assert reducido.precision == 30
        assert reducido.usos == 5
        assert reducido.efecto == "Causes a one-hit KO."

    def test_lista_varios_movimientos(self, session: Session, db: DBMovimientos):
        db.cargar_movimientos(session, [perforador, puño_cometido])
        lista = db.lista_movimientos_reducido(session)
        assert len(lista) == 2
        assert lista[0].nombre == "Perforador"
        assert lista[0].efecto == "Causes a one-hit KO."
        assert lista[1].nombre == "Puño Cometido"
        assert lista[1].efecto == "Regular damage with no additional effect."

    def test_pokemon_asociados(self, session: Session, db: DBMovimientos):
        db.cargar_movimientos(session, [perforador])
        mov = db.buscar_movimiento(session, 32)
        assert mov.pokemon_por_huevo[0].nombre == "nidoran-m"
        assert mov.pokemon_por_nivel[0].nombre == "nidorino"
        assert mov.pokemon_por_maquina[0].nombre == "nidorina"
