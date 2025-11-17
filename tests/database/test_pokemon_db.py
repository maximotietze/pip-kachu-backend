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
def tipo_veneno(session: Session):
    tipo = Tipo(id=4, nombre="Veneno")
    session.add(tipo)
    session.commit()
    return tipo


@pytest.fixture
def tipo_tierra(session: Session):
    tipo = Tipo(id=5, nombre="Tierra")
    session.add(tipo)
    session.commit()
    return tipo


@pytest.fixture
def tipo_psiquico(session: Session):
    tipo = Tipo(id=14, nombre="Psíquico")
    session.add(tipo)
    session.commit()
    return tipo


@pytest.fixture
def tipo_normal(session: Session):
    tipo = Tipo(id=1, nombre="Normal")
    session.add(tipo)
    session.commit()
    return tipo


@pytest.fixture
def debilidad_veneno_tierra(session: Session, tipo_veneno, tipo_tierra):
    debilidad = Debilidad(tipo_id=4, tipo_debilidad_id=5)
    session.add(debilidad)
    session.commit()
    return debilidad


@pytest.fixture
def debilidad_veneno_psiquico(session: Session, tipo_veneno, tipo_psiquico):
    debilidad = Debilidad(tipo_id=4, tipo_debilidad_id=14)
    session.add(debilidad)
    session.commit()
    return debilidad


@pytest.fixture
def nidorina(session: Session):
    pokemon = PokemonTabla(
        id=30,
        nombre="nidorina",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
        altura=0.8,
        peso=20.0,
    )
    session.add(pokemon)
    session.commit()
    return pokemon


@pytest.fixture
def nidoqueen(session: Session):
    pokemon = PokemonTabla(
        id=31,
        nombre="nidoqueen",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/31.png",
        altura=1.3,
        peso=60.0,
    )
    session.add(pokemon)
    session.commit()
    return pokemon


@pytest.fixture
def nidorina_tipo(session: Session, nidorina, tipo_veneno):
    pokemon_tipo = PokemonTipo(pokemon_id=30, tipo_id_1=4, tipo_id_2=None)
    session.add(pokemon_tipo)
    session.commit()
    return pokemon_tipo


@pytest.fixture
def nidoqueen_tipo(session: Session, nidoqueen, tipo_veneno, tipo_tierra):
    pokemon_tipo = PokemonTipo(pokemon_id=31, tipo_id_1=4, tipo_id_2=5)
    session.add(pokemon_tipo)
    session.commit()
    return pokemon_tipo


@pytest.fixture
def estadisticas_nidorina(session: Session, nidorina):
    estadistica = Estadistica(
        pokemon_id=30,
        ataque=62,
        defensa=67,
        ataque_especial=55,
        defensa_especial=55,
        puntos_de_golpe=70,
        velocidad=56,
    )
    session.add(estadistica)
    session.commit()
    return estadistica


@pytest.fixture
def estadisticas_nidoqueen(session: Session, nidoqueen):
    estadistica = Estadistica(
        pokemon_id=31,
        ataque=92,
        defensa=87,
        ataque_especial=75,
        defensa_especial=85,
        puntos_de_golpe=90,
        velocidad=76,
    )
    session.add(estadistica)
    session.commit()
    return estadistica


@pytest.fixture
def evolucion_nidoqueen(session: Session, nidorina, nidoqueen):
    evolucion = Evolucion(pokemon_id=30, id_evolucion=31)
    session.add(evolucion)
    session.commit()
    return evolucion


@pytest.fixture
def movimiento_perforador(session: Session, tipo_normal):
    movimiento = Movimiento(
        id=32,
        nombre="Perforador",
        tipo_id=tipo_normal.id,
        categoria="físico",
        potencia=0,
        precision=30,
        usos=5,
        efecto="Causes a one-hit KO.",
    )
    session.add(movimiento)
    session.commit()
    return movimiento


@pytest.fixture
def movimiento_arañazo(session: Session, tipo_normal):
    movimiento = Movimiento(
        id=10,
        nombre="Arañazo",
        tipo_id=tipo_normal.id,
        categoria="físico",
        potencia=40,
        precision=100,
        usos=35,
        efecto="Inflicts regular damage with no additional effect.",
    )
    session.add(movimiento)
    session.commit()
    return movimiento


@pytest.fixture
def nidorina_movimiento_nivel(session: Session, nidorina, movimiento_arañazo):
    pokemon_movimiento = PokemonMovimiento(pokemon_id=30, move_id=10, method_id=1)
    session.add(pokemon_movimiento)
    session.commit()
    return pokemon_movimiento


@pytest.fixture
def nidorina_movimiento_maquina(session: Session, nidorina, movimiento_perforador):
    pokemon_movimiento = PokemonMovimiento(pokemon_id=30, move_id=32, method_id=4)
    session.add(pokemon_movimiento)
    session.commit()
    return pokemon_movimiento


class TestDBPokemons:
    def test_lista_vacia(self, session: Session, db: DBPokemons):
        assert (
            db.lista_pokemons(session, filtros=FiltroPokemon(limit=50, offset=0)) == []
        )

    def test_cargar_y_listar(self, session: Session, db: DBPokemons, nidorina_tipo):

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
        debilidad_veneno_tierra,
        debilidad_veneno_psiquico,
        nidorina_tipo,
        nidoqueen_tipo,
        estadisticas_nidorina,
        evolucion_nidoqueen,
        nidorina_movimiento_nivel,
        nidorina_movimiento_maquina,
    ):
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

    def test_filtrar_por_tipo(self, session: Session, db: DBPokemons, nidorina_tipo):

        filtro_tipo = FiltroPokemon(tipo=4, limit=50, offset=0)
        filtrados = db.filtrar_pokemons(session, filtro_tipo)

        assert len(filtrados) == 1
        assert filtrados[0].id == 30
        assert filtrados[0].nombre == "nidorina"

    def test_filtrar_por_nombre_parcial(
        self, session: Session, db: DBPokemons, nidorina_tipo
    ):

        filtro_nombre = FiltroPokemon(nombre_parcial="nido", limit=50, offset=0)
        filtrados = db.filtrar_pokemons(session, filtro_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].nombre == "nidorina"

    def test_filtrar_por_tipo_y_nombre(
        self, session: Session, db: DBPokemons, nidorina_tipo
    ):

        filtro_tipo_y_nombre = FiltroPokemon(
            tipo=4, nombre_parcial="nido", limit=50, offset=0
        )
        filtrados = db.filtrar_pokemons(session, filtro_tipo_y_nombre)

        assert len(filtrados) == 1
        assert filtrados[0].id == 30

    def test_filtrar_no_encontrado(
        self, session: Session, db: DBPokemons, nidorina_tipo
    ):
        filtro_no_encontrado = FiltroPokemon(
            tipo=99, nombre_parcial="zz", limit=50, offset=0
        )

        with pytest.raises(HTTPException, match="404: No se encontraron Pokémon"):
            db.filtrar_pokemons(session, filtro_no_encontrado)

    def test_filtrar_por_min_stat(
        self,
        session: Session,
        db: DBPokemons,
        nidorina_tipo,
        nidoqueen_tipo,
        estadisticas_nidorina,
        estadisticas_nidoqueen,
    ):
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
        nidorina_tipo,
        nidoqueen_tipo,
        estadisticas_nidorina,
        estadisticas_nidoqueen,
    ):
        filtro_combinado = FiltroPokemon(tipo=4, min_stat=400, limit=50, offset=0)
        filtrados = db.filtrar_pokemons(session, filtro_combinado)

        assert len(filtrados) == 1
        assert filtrados[0].id == 31
        assert filtrados[0].nombre == "nidoqueen"
