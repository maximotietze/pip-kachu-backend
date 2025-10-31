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
from models.movimiento import MovimientoReducido, FiltroMovimiento


# Fixture de DB
@pytest.fixture
def db():
    return DBMovimientos()


class TestDBMovimientos:
    def test_lista_vacia(self, session: Session, db: DBMovimientos):
        assert db.lista_movimientos(session) == []

    def test_cargar_y_listar(self, session: Session, db: DBMovimientos):
        tipo_normal = Tipo(id=1, nombre="Normal")
        movimiento_arañazo = MovimientoTabla(
            id=10,
            nombre="Arañazo",
            tipo_id=1,
            categoria="físico",
            potencia=40,
            precision=100,
            usos=35,
            efecto="Inflicts regular damage with no additional effect.",
        )

        # Agregar datos mínimos
        session.add(tipo_normal)
        session.add(movimiento_arañazo)
        session.commit()

        lista = db.lista_movimientos(session)
        assert len(lista) == 1
        assert lista[0].nombre == "Arañazo"
        assert lista[0].id == 10
        assert lista[0].tipo.nombre == "Normal"
        assert lista[0].categoria == "físico"
        assert lista[0].potencia == 40

    def test_buscar_valido(self, session: Session, db: DBMovimientos):
        tipo_normal = Tipo(id=1, nombre="Normal")
        tipo_veneno = Tipo(id=4, nombre="Veneno")

        nidorina = PokemonTabla(
            id=30,
            nombre="nidorina",
            imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
            altura=0.8,
            peso=20.0,
        )
        pikachu = PokemonTabla(
            id=25,
            nombre="pikachu",
            imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png",
            altura=0.4,
            peso=6.0,
        )
        bulbasaur = PokemonTabla(
            id=1,
            nombre="bulbasaur",
            imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/1.png",
            altura=0.7,
            peso=6.9,
        )

        nidorina_tipo = PokemonTipo(pokemon_id=30, tipo_id_1=4, tipo_id_2=None)
        pikachu_tipo = PokemonTipo(pokemon_id=25, tipo_id_1=1, tipo_id_2=None)
        bulbasaur_tipo = PokemonTipo(pokemon_id=1, tipo_id_1=4, tipo_id_2=None)

        movimiento_arañazo = MovimientoTabla(
            id=10,
            nombre="Arañazo",
            tipo_id=1,
            categoria="físico",
            potencia=40,
            precision=100,
            usos=35,
            efecto="Inflicts regular damage with no additional effect.",
        )

        # Movimiento aprendido por nivel (method_id=1)
        nidorina_movimiento_nivel = PokemonMovimiento(
            pokemon_id=30, move_id=10, method_id=1
        )
        # Movimiento aprendido por huevo (method_id=2)
        pikachu_movimiento_huevo = PokemonMovimiento(
            pokemon_id=25, move_id=10, method_id=2
        )
        # Movimiento aprendido por máquina (method_id=4)
        bulbasaur_movimiento_maquina = PokemonMovimiento(
            pokemon_id=1, move_id=10, method_id=4
        )

        # Agregar todos los datos necesarios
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

        # Tipo
        assert encontrado.tipo.nombre == "Normal"

        # Pokemons por nivel
        assert len(encontrado.pokemon_por_nivel) == 1
        assert encontrado.pokemon_por_nivel[0].id == 30
        assert encontrado.pokemon_por_nivel[0].nombre == "nidorina"

        # Pokemons por huevo
        assert len(encontrado.pokemon_por_huevo) == 1
        assert encontrado.pokemon_por_huevo[0].id == 25
        assert encontrado.pokemon_por_huevo[0].nombre == "pikachu"

        # Pokemons por máquina
        assert len(encontrado.pokemon_por_maquina) == 1
        assert encontrado.pokemon_por_maquina[0].id == 1
        assert encontrado.pokemon_por_maquina[0].nombre == "bulbasaur"

    def test_buscar_no_existente(self, session: Session, db: DBMovimientos):
        with pytest.raises(HTTPException, match="Movimiento no encontrado"):
            db.buscar_movimiento(session, 999)

    def test_filtrar_por_tipo(self, session: Session, db: DBMovimientos):
        tipo_normal = Tipo(id=1, nombre="Normal")
        tipo_fuego = Tipo(id=10, nombre="Fuego")

        movimiento_arañazo = MovimientoTabla(
            id=10,
            nombre="Arañazo",
            tipo_id=1,
            categoria="físico",
            potencia=40,
            precision=100,
            usos=35,
            efecto="Inflicts regular damage with no additional effect.",
        )
        movimiento_ascuas = MovimientoTabla(
            id=52,
            nombre="Ascuas",
            tipo_id=10,
            categoria="especial",
            potencia=40,
            precision=100,
            usos=25,
            efecto="Has a 10% chance to burn the target.",
        )

        session.add(tipo_normal)
        session.add(tipo_fuego)
        session.add(movimiento_arañazo)
        session.add(movimiento_ascuas)
        session.commit()

        filtro_tipo = FiltroMovimiento(tipo=1)
        filtrados = db.filtrar_movimientos(session, filtro_tipo)

        assert len(filtrados) == 1
        assert filtrados[0].id == 10
        assert filtrados[0].nombre == "Arañazo"
        assert filtrados[0].tipo.nombre == "Normal"

    def test_filtrar_por_nombre_parcial(self, session: Session, db: DBMovimientos):
        tipo_normal = Tipo(id=1, nombre="Normal")

        movimiento_arañazo = MovimientoTabla(
            id=10,
            nombre="Arañazo",
            tipo_id=1,
            categoria="físico",
            potencia=40,
            precision=100,
            usos=35,
            efecto="Inflicts regular damage with no additional effect.",
        )
        movimiento_placaje = MovimientoTabla(
            id=33,
            nombre="Placaje",
            tipo_id=1,
            categoria="físico",
            potencia=40,
            precision=100,
            usos=35,
            efecto="Inflicts regular damage with no additional effect.",
        )

        session.add(tipo_normal)
        session.add(movimiento_arañazo)
        session.add(movimiento_placaje)
        session.commit()

        filtro_nombre = FiltroMovimiento(nombre_parcial="Ara")
        filtrados = db.filtrar_movimientos(session, filtro_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].nombre == "Arañazo"

    def test_filtrar_por_tipo_y_nombre(self, session: Session, db: DBMovimientos):
        tipo_normal = Tipo(id=1, nombre="Normal")
        tipo_fuego = Tipo(id=10, nombre="Fuego")

        movimiento_arañazo = MovimientoTabla(
            id=10,
            nombre="Arañazo",
            tipo_id=1,
            categoria="físico",
            potencia=40,
            precision=100,
            usos=35,
            efecto="Inflicts regular damage with no additional effect.",
        )
        movimiento_ascuas = MovimientoTabla(
            id=52,
            nombre="Ascuas",
            tipo_id=10,
            categoria="especial",
            potencia=40,
            precision=100,
            usos=25,
            efecto="Has a 10% chance to burn the target.",
        )

        session.add(tipo_normal)
        session.add(tipo_fuego)
        session.add(movimiento_arañazo)
        session.add(movimiento_ascuas)
        session.commit()

        filtro_tipo_y_nombre = FiltroMovimiento(tipo=1, nombre_parcial="Ara")
        filtrados = db.filtrar_movimientos(session, filtro_tipo_y_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].id == 10
        assert filtrados[0].nombre == "Arañazo"

    def test_filtrar_no_encontrado(self, session: Session, db: DBMovimientos):
        tipo_normal = Tipo(id=1, nombre="Normal")
        movimiento_arañazo = MovimientoTabla(
            id=10,
            nombre="Arañazo",
            tipo_id=1,
            categoria="físico",
            potencia=40,
            precision=100,
            usos=35,
            efecto="Inflicts regular damage with no additional effect.",
        )

        session.add(tipo_normal)
        session.add(movimiento_arañazo)
        session.commit()

        filtro_no_encontrado = FiltroMovimiento(tipo=99, nombre_parcial="zz")
        filtrados = db.filtrar_movimientos(session, filtro_no_encontrado)

        assert filtrados == []
