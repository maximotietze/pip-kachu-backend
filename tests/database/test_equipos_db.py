import pytest

from fastapi import HTTPException
from database.equipo import DBEquipos

from models.equipo import Equipo, EquipoCompleto, EquipoReducido, CrearEquipo
from models.integrante import (
    Integrante,
    IntegranteReducido,
    AgregarIntegrante,
    EditarIntegrante,
)
from models.pokemon import Pokemon, PokemonReducido, PokemonIntegrante
from models.estadisticas import Estadistica
from models.tipo import Tipo, TipoPokemon
from models.movimiento import Movimiento, MovimientoReducido, AgregarMovimiento


@pytest.fixture
def db():
    return DBEquipos()


@pytest.fixture
def movimiento_arañazo():
    return MovimientoReducido(
        id=10,
        nombre="Arañazo",
        tipo=Tipo(id=1, nombre="Normal"),
        categoria="físico",
        potencia=40,
        precision=100,
        usos=35,
        efecto="Inflicts regular damage with no additional effect.",
    )


@pytest.fixture
def movimiento_arañazo_completo():
    return Movimiento(
        id=10,
        nombre="Arañazo",
        tipo=Tipo(id=1, nombre="Normal"),
        categoria="físico",
        potencia=40,
        precision=100,
        usos=35,
        efecto="Inflicts regular damage with no additional effect.",
        pokemon_por_huevo=[],
        pokemon_por_nivel=[],
        pokemon_por_maquina=[],
    )


@pytest.fixture
def tipo_veneno():
    debilidades = [Tipo(id=5, nombre="Tierra"), Tipo(id=14, nombre="Psíquico")]
    return TipoPokemon(id=4, nombre="Veneno", debilidad=debilidades)


@pytest.fixture
def estadisticas_nidorina():
    return Estadistica(
        ataque=62,
        defensa=67,
        ataque_especial=55,
        defensa_especial=55,
        puntos_de_golpe=70,
        velocidad=56,
    )


@pytest.fixture
def nidorina(tipo_veneno, estadisticas_nidorina, movimiento_arañazo):
    return Pokemon(
        id=30,
        nombre="nidorina",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
        altura=0.8,
        peso=20.0,
        tipos=[tipo_veneno],
        estadisticas=estadisticas_nidorina,
        evoluciones=[],
        movimientos_huevo=[],
        movimientos_maquina=[],
        movimientos_nivel=[movimiento_arañazo],
    )


@pytest.fixture
def nidorina_reducido(tipo_veneno):
    return PokemonReducido(
        id=30,
        nombre="nidorina",
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
        tipos=[Tipo(id=tipo_veneno.id, nombre=tipo_veneno.nombre)],
    )


@pytest.fixture
def nidorina_integrante(tipo_veneno, estadisticas_nidorina):
    return PokemonIntegrante(
        id=30,
        imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
        nombre="nidorina",
        estadisticas=estadisticas_nidorina,
        tipos=[Tipo(id=tipo_veneno.id, nombre=tipo_veneno.nombre)],
    )


@pytest.fixture
def integrante_nidorina(nidorina_integrante, movimiento_arañazo):
    return Integrante(
        id=1,
        apodo="Nina",
        pokemon=nidorina_integrante,
        movimientos=[movimiento_arañazo],
    )


@pytest.fixture
def integrante_nidorina_reducido(nidorina_reducido, movimiento_arañazo):
    return IntegranteReducido(
        id=1,
        apodo="Nina",
        pokemon=nidorina_reducido,
        movimientos=[movimiento_arañazo],
    )


@pytest.fixture
def equipo_con_integrante(integrante_nidorina_reducido):
    return Equipo(
        id=1,
        nombre="Equipo Prueba",
        integrantes=[integrante_nidorina_reducido],
    )


@pytest.fixture
def equipo_con_integrante_reducido():
    return EquipoReducido(
        id=1,
        nombre="Equipo Prueba",
        cantidad_integrantes=1,
    )


@pytest.fixture
def equipo_con_integrante_completo(integrante_nidorina):
    return EquipoCompleto(
        id=1,
        nombre="Equipo Prueba",
        integrantes=[integrante_nidorina],
    )


class TestDBEquipos:
    # Test para listar equipos cuando la base de datos está vacía
    def test_lista_vacia(self, db):
        assert db.lista_equipos() == []

    def test_cargar_y_listar_equipos(
        self, db, equipo_con_integrante, equipo_con_integrante_reducido
    ):
        db.cargar_equipos([equipo_con_integrante])

        assert db.lista_equipos() == [equipo_con_integrante_reducido]

    # Test para crear un nuevo equipo
    def test_crear_equipo(self, db):
        crear_equipo = CrearEquipo(nombre="Equipo Nuevo")
        equipo_creado = db.crear_equipo(crear_equipo)

        assert equipo_creado.nombre == "Equipo Nuevo"
        assert equipo_creado.integrantes == []
        assert equipo_creado.id == 1

    # Test para crear un equipo con nombre duplicado y verificar que lanza una excepción
    def test_crear_equipo_duplicado(self, db):
        crear_equipo = CrearEquipo(nombre="Equipo Duplicado")
        db.crear_equipo(crear_equipo)

        with pytest.raises(
            HTTPException, match=f"El equipo {crear_equipo.nombre} ya existe"
        ):
            db.crear_equipo(crear_equipo)

    def test_mostrar_equipo_valido(
        self, db, nidorina, equipo_con_integrante, equipo_con_integrante_completo
    ):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([equipo_con_integrante])
        encontrado = db.mostrar_equipo(1)

        assert encontrado == equipo_con_integrante_completo

    def test_mostrar_equipo_no_existente(self, db, equipo_con_integrante):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.mostrar_equipo(999)

    def test_actualizar_equipo(
        self, db, equipo_con_integrante, integrante_nidorina_reducido
    ):
        db.cargar_equipos([equipo_con_integrante])
        equipo_actualizado = db.actualizar_equipo(1, CrearEquipo(nombre="Nuevo Nombre"))

        assert equipo_actualizado.nombre == "Nuevo Nombre"
        assert equipo_actualizado.integrantes == [integrante_nidorina_reducido]
        assert equipo_actualizado.id == 1

    def test_actualizar_equipo_no_existente(self, db, equipo_con_integrante):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.actualizar_equipo(999, CrearEquipo(nombre="No Existe"))

    def test_eliminar_equipo(self, db, equipo_con_integrante):
        db.cargar_equipos([equipo_con_integrante])
        equipo_eliminado = db.eliminar_equipo(1)

        assert equipo_eliminado == equipo_con_integrante
        assert db.lista_equipos() == []

    def test_eliminar_equipo_no_existente(self, db, equipo_con_integrante):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.eliminar_equipo(999)

    def test_eliminar_integrante(
        self, db, equipo_con_integrante, integrante_nidorina_reducido
    ):
        db.cargar_equipos([equipo_con_integrante])
        integrante_eliminado = db.eliminar_integrante(1, 1)

        assert integrante_eliminado == integrante_nidorina_reducido

    def test_eliminar_integrante_equipo_no_existente(self, db, equipo_con_integrante):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="No existe el equipo con id 999"):
            db.eliminar_integrante(999, 1)

    def test_eliminar_integrante_no_existente(self, db, equipo_con_integrante):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(
            HTTPException,
            match="No existe el integrante con id 999",
        ):
            db.eliminar_integrante(1, 999)

    def test_lista_varios_equipos(
        self, db, equipo_con_integrante, equipo_con_integrante_reducido
    ):
        equipo_dos = Equipo(id=2, nombre="Equipo Dos", integrantes=[])
        equipo_reducido_dos = EquipoReducido(
            id=2, nombre="Equipo Dos", cantidad_integrantes=0
        )

        db.cargar_equipos([equipo_con_integrante, equipo_dos])
        lista = db.lista_equipos()

        assert len(lista) == 2
        assert lista[0] == equipo_con_integrante_reducido
        assert lista[1] == equipo_reducido_dos

    def test_agregar_integrante(self, db, nidorina):
        db.cargar_pokemons([nidorina])

        equipo_vacio = Equipo(id=1, nombre="Equipo Test", integrantes=[])
        db.cargar_equipos([equipo_vacio])

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nidorina Test")
        integrante_agregado = db.agregar_integrante(1, nuevo_integrante)

        assert integrante_agregado.apodo == "Nidorina Test"
        assert integrante_agregado.pokemon.id == 30
        assert integrante_agregado.id == 1

    # Test para agregar un pokemon inexistente a un integrante y verificar que lanza una excepción
    def test_agregar_integrante_pokemon_inexistente(self, db):
        equipo_vacio = Equipo(id=1, nombre="Equipo Test", integrantes=[])
        db.cargar_equipos([equipo_vacio])

        nuevo_integrante = AgregarIntegrante(id_pokemon=9999, apodo="Pokemon Falso")

        with pytest.raises(HTTPException, match="El pokemon con id 9999 no existe"):
            db.agregar_integrante(1, nuevo_integrante)

    def test_agregar_movimiento_integrante(
        self, db, nidorina, equipo_con_integrante, movimiento_arañazo_completo
    ):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([equipo_con_integrante])
        db.cargar_movimientos([movimiento_arañazo_completo])

        nuevo_movimiento = AgregarMovimiento(id_movimiento=10)
        movimiento_agregado = db.agregar_movimiento(1, 1, nuevo_movimiento)

        assert movimiento_agregado.id == 10

    def test_agregar_movimiento_integrante_invalido(
        self, db, nidorina, equipo_con_integrante
    ):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([equipo_con_integrante])

        movimiento_invalido = AgregarMovimiento(id_movimiento=9999)

        with pytest.raises(
            HTTPException,
            match="El movimiento con id",
        ):
            db.agregar_movimiento(1, 1, movimiento_invalido)

    def test_editar_integrante_equipo(self, db, nidorina, equipo_con_integrante):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([equipo_con_integrante])

        nueva_info = EditarIntegrante(apodo="Nuevo Apodo", movimientos=[10])
        integrante_editado = db.editar_integrante(1, 1, nueva_info)

        assert integrante_editado.apodo == "Nuevo Apodo"
        assert len(integrante_editado.movimientos) == 1
        assert integrante_editado.movimientos[0].id == 10

    def test_editar_integrante_demasiados_movimientos(self, db, equipo_con_integrante):
        db.cargar_equipos([equipo_con_integrante])

        nueva_info = EditarIntegrante(apodo="Test", movimientos=[10, 11, 12, 13, 14])

        with pytest.raises(HTTPException, match="Has alcanzado el maximo"):
            db.editar_integrante(1, 1, nueva_info)
