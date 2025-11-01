import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database.pokemon import DBPokemons
from models.tablas import (
    Pokemon as PokemonTabla,
    Tipo,
    PokemonTipo,
    Estadistica,
    Evolucion,
    Movimiento,
    PokemonMovimiento,
    Debilidad,
)
from models.pokemon import FiltroPokemon


@pytest.fixture
def db():
    return DBPokemons()


@pytest.fixture
def tipo_veneno():
    return Tipo(id=4, nombre="Veneno")


@pytest.fixture
def tipo_tierra():
    return Tipo(id=5, nombre="Tierra")


@pytest.fixture
def tipo_psiquico():
    return Tipo(id=14, nombre="Psíquico")


@pytest.fixture
def tipo_normal():
    return Tipo(id=1, nombre="Normal")


@pytest.fixture
def debilidad_veneno_tierra():
    return Debilidad(tipo_id=4, tipo_debilidad_id=5)


@pytest.fixture
def debilidad_veneno_psiquico():
    return Debilidad(tipo_id=4, tipo_debilidad_id=14)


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
def nidoqueen():
    return PokemonTabla(
        id=31,
        nombre="nidoqueen",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/31.png",
        altura=1.3,
        peso=60.0,
    )


@pytest.fixture
def nidorina_tipo():
    return PokemonTipo(pokemon_id=30, tipo_id_1=4, tipo_id_2=None)


@pytest.fixture
def nidoqueen_tipo():
    return PokemonTipo(pokemon_id=31, tipo_id_1=4, tipo_id_2=5)


@pytest.fixture
def estadisticas_nidorina():
    return Estadistica(
        pokemon_id=30,
        ataque=62,
        defensa=67,
        ataque_especial=55,
        defensa_especial=55,
        puntos_de_golpe=70,
        velocidad=56,
    )


@pytest.fixture
def estadisticas_nidoqueen():
    return Estadistica(
        pokemon_id=31,
        ataque=92,
        defensa=87,
        ataque_especial=75,
        defensa_especial=85,
        puntos_de_golpe=90,
        velocidad=76,
    )


@pytest.fixture
def evolucion_nidoqueen():
    return Evolucion(pokemon_id=30, id_evolucion=31)


@pytest.fixture
def movimiento_perforador(tipo_normal):
    return Movimiento(
        id=32,
        nombre="Perforador",
        tipo_id=tipo_normal.id,
        categoria="físico",
        potencia=0,
        precision=30,
        usos=5,
        efecto="Causes a one-hit KO.",
    )


@pytest.fixture
def movimiento_arañazo(tipo_normal):
    return Movimiento(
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
def nidorina_movimiento_nivel():
    return PokemonMovimiento(pokemon_id=30, move_id=10, method_id=1)


@pytest.fixture
def nidorina_movimiento_maquina():
    return PokemonMovimiento(pokemon_id=30, move_id=32, method_id=4)


class TestDBPokemons:
    def test_lista_vacia(self, session: Session, db: DBPokemons):
        assert (
            db.lista_pokemons(session, filtros=FiltroPokemon(limit=50, offset=0)) == []
        )

    def test_cargar_y_listar(
        self, session: Session, db: DBPokemons, tipo_veneno, nidorina, nidorina_tipo
    ):
        session.add(tipo_veneno)
        session.add(nidorina)
        session.add(nidorina_tipo)
        session.commit()

        lista = db.lista_pokemons(session, filtros=FiltroPokemon(limit=50, offset=0))
        assert len(lista) == 1
        assert lista[0].nombre == "nidorina"
        assert lista[0].id == 30
        assert len(lista[0].tipos) == 1
        assert lista[0].tipos[0].nombre == "Veneno"

    def test_buscar_valido(
        self,
        session: Session,
        db: DBPokemons,
        tipo_veneno,
        tipo_tierra,
        tipo_psiquico,
        tipo_normal,
        debilidad_veneno_tierra,
        debilidad_veneno_psiquico,
        nidorina,
        nidoqueen,
        nidorina_tipo,
        estadisticas_nidorina,
        evolucion_nidoqueen,
        movimiento_arañazo,
        movimiento_perforador,
        nidorina_movimiento_nivel,
        nidorina_movimiento_maquina,
    ):
        session.add(tipo_veneno)
        session.add(tipo_tierra)
        session.add(tipo_psiquico)
        session.add(tipo_normal)
        session.commit()

        session.add(debilidad_veneno_tierra)
        session.add(debilidad_veneno_psiquico)
        session.commit()

        session.add(nidorina)
        session.add(nidoqueen)
        session.commit()

        session.add(nidorina_tipo)
        session.add(estadisticas_nidorina)
        session.add(evolucion_nidoqueen)
        session.commit()

        session.add(movimiento_arañazo)
        session.add(movimiento_perforador)
        session.commit()

        session.add(nidorina_movimiento_nivel)
        session.add(nidorina_movimiento_maquina)
        session.commit()

        encontrado = db.buscar_pokemon(session, 30)

        assert encontrado.id == 30
        assert encontrado.nombre == "nidorina"
        assert encontrado.altura == 0.8
        assert encontrado.peso == 20.0

        assert encontrado.estadisticas.ataque == 62
        assert encontrado.estadisticas.defensa == 67

        assert len(encontrado.tipos) == 1
        assert encontrado.tipos[0].nombre == "Veneno"

        assert len(encontrado.evoluciones) == 1
        assert encontrado.evoluciones[0].id == 31
        assert encontrado.evoluciones[0].nombre == "nidoqueen"

        assert len(encontrado.movimientos_nivel) == 1
        assert encontrado.movimientos_nivel[0].nombre == "Arañazo"

        assert len(encontrado.movimientos_maquina) == 1
        assert encontrado.movimientos_maquina[0].nombre == "Perforador"

        assert encontrado.movimientos_huevo == []

    def test_buscar_no_existente(self, session: Session, db: DBPokemons):
        with pytest.raises(HTTPException, match="Pokemon no encontrado"):
            db.buscar_pokemon(session, 999)

    def test_filtrar_por_tipo(
        self, session: Session, db: DBPokemons, tipo_veneno, nidorina, nidorina_tipo
    ):
        session.add(tipo_veneno)
        session.add(nidorina)
        session.add(nidorina_tipo)
        session.commit()

        filtro_tipo = FiltroPokemon(tipo=4, limit=50, offset=0)
        filtrados = db.filtrar_pokemons(session, filtro_tipo)

        assert len(filtrados) == 1
        assert filtrados[0].id == 30
        assert filtrados[0].nombre == "nidorina"

    def test_filtrar_por_nombre_parcial(
        self, session: Session, db: DBPokemons, tipo_veneno, nidorina, nidorina_tipo
    ):
        session.add(tipo_veneno)
        session.add(nidorina)
        session.add(nidorina_tipo)
        session.commit()

        filtro_nombre = FiltroPokemon(nombre_parcial="nido", limit=50, offset=0)
        filtrados = db.filtrar_pokemons(session, filtro_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].nombre == "nidorina"

    def test_filtrar_por_tipo_y_nombre(
        self, session: Session, db: DBPokemons, tipo_veneno, nidorina, nidorina_tipo
    ):
        session.add(tipo_veneno)
        session.add(nidorina)
        session.add(nidorina_tipo)
        session.commit()

        filtro_tipo_y_nombre = FiltroPokemon(
            tipo=4, nombre_parcial="nido", limit=50, offset=0
        )
        filtrados = db.filtrar_pokemons(session, filtro_tipo_y_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].id == 30

    def test_filtrar_no_encontrado(self, session: Session, db: DBPokemons, nidorina):
        session.add(nidorina)
        session.commit()

        filtro_no_encontrado = FiltroPokemon(
            tipo=99, nombre_parcial="zz", limit=50, offset=0
        )

        with pytest.raises(HTTPException, match="404: No se encontraron Pokémon"):
            db.filtrar_pokemons(session, filtro_no_encontrado)

    def test_filtrar_por_min_stat(
        self,
        session: Session,
        db: DBPokemons,
        tipo_veneno,
        tipo_normal,
        nidorina,
        nidoqueen,
        nidorina_tipo,
        nidoqueen_tipo,
        estadisticas_nidorina,
        estadisticas_nidoqueen,
    ):
        session.add(tipo_veneno)
        session.add(tipo_normal)
        session.commit()

        session.add(nidorina)
        session.add(nidoqueen)
        session.commit()

        session.add(nidorina_tipo)
        session.add(nidoqueen_tipo)
        session.commit()

        session.add(estadisticas_nidorina)
        session.add(estadisticas_nidoqueen)
        session.commit()

        filtro_min_stat = FiltroPokemon(min_stat=400, limit=50, offset=0)
        filtrados = db.filtrar_pokemons(session, filtro_min_stat)

        assert len(filtrados) == 1
        assert filtrados[0].id == 31
        assert filtrados[0].nombre == "nidoqueen"

        filtro_min_stat_bajo = FiltroPokemon(min_stat=300, limit=50, offset=0)
        filtrados_bajo = db.filtrar_pokemons(session, filtro_min_stat_bajo)

        assert len(filtrados_bajo) == 2

    def test_filtrar_por_tipo_y_min_stat(
        self,
        session: Session,
        db: DBPokemons,
        tipo_veneno,
        tipo_tierra,
        nidorina,
        nidoqueen,
        nidorina_tipo,
        nidoqueen_tipo,
        estadisticas_nidorina,
        estadisticas_nidoqueen,
    ):
        session.add(tipo_veneno)
        session.add(tipo_tierra)
        session.commit()

        session.add(nidorina)
        session.add(nidoqueen)
        session.commit()

        session.add(nidorina_tipo)
        session.add(nidoqueen_tipo)
        session.commit()

        session.add(estadisticas_nidorina)
        session.add(estadisticas_nidoqueen)
        session.commit()

        filtro_combinado = FiltroPokemon(tipo=4, min_stat=400, limit=50, offset=0)
        filtrados = db.filtrar_pokemons(session, filtro_combinado)

        assert len(filtrados) == 1
        assert filtrados[0].id == 31
        assert filtrados[0].nombre == "nidoqueen"
