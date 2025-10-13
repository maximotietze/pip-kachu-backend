import pytest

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
from models.movimiento import MovimientoReducido, AgregarMovimiento

from fastapi import HTTPException

# Datos de prueba

debilidades_veneno = [Tipo(id=5, nombre="Tierra"), Tipo(id=14, nombre="Psíquico")]


tipo_veneno = TipoPokemon(id=4, nombre="Veneno", debilidad=debilidades_veneno)


estadisticas_nidorina = Estadistica(
    ataque=62,
    defensa=67,
    ataque_especial=55,
    defensa_especial=55,
    puntos_de_golpe=70,
    velocidad=56,
)


movimiento_arañazo = MovimientoReducido(
    id=10,
    nombre="Arañazo",
    tipo=Tipo(id=1, nombre="Normal"),
    categoria="físico",
    potencia=40,
    precision=100,
    usos=35,
    efecto="Inflicts regular damage with no additional effect.",
)


nidorina = Pokemon(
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


nidorina_reducido = PokemonReducido(
    id=30,
    nombre="nidorina",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
    tipos=[Tipo(id=tipo_veneno.id, nombre=tipo_veneno.nombre)],
)


nidorina_integrante = PokemonIntegrante(
    id=30,
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
    nombre="nidorina",
    estadisticas=estadisticas_nidorina,
    tipos=[Tipo(id=tipo_veneno.id, nombre=tipo_veneno.nombre)],
)


integrante_nidorina = Integrante(
    id=1,
    apodo="Nina",
    pokemon=nidorina_integrante,
    movimientos=[movimiento_arañazo],
)


integrante_nidorina_reducido = IntegranteReducido(
    id=1,
    apodo="Nina",
    pokemon=nidorina_reducido,
    movimientos=[movimiento_arañazo],
)


equipo_con_integrante = Equipo(
    id=1,
    nombre="Equipo Prueba",
    integrantes=[integrante_nidorina_reducido],
)


equipo_con_integrante_reducido = EquipoReducido(
    id=1,
    nombre="Equipo Prueba",
    cantidad_integrantes=1,
)


equipo_con_integrante_completo = EquipoCompleto(
    id=1,
    nombre="Equipo Prueba",
    integrantes=[integrante_nidorina],
)


# Fixture para la base de datos de equipos
@pytest.fixture
def db():
    return DBEquipos()


# Test para crear un equipo con un integrante
def crear_equipo_con_integrante():
    return Equipo(
        id=1,
        nombre="Equipo Prueba",
        integrantes=[
            IntegranteReducido(
                id=1,
                apodo="Nina",
                pokemon=nidorina_reducido,
                movimientos=[movimiento_arañazo],
            )
        ],
    )


class TestDBEquipos:
    # Test para listar equipos cuando la base de datos está vacía
    def test_lista_vacia(self, db):
        assert db.lista_equipos() == []

    # Test para cargar y listar equipos
    def test_cargar_y_listar_equipos(self, db):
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

    # Test para mostrar un equipo por id
    def test_mostrar_equipo_valido(self, db):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([equipo_con_integrante])
        encontrado = db.mostrar_equipo(1)

        assert encontrado == equipo_con_integrante_completo

    # Test para mostrar un equipo que no existe y verificar que lanza una excepción
    def test_mostrar_equipo_no_existente(self, db):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.mostrar_equipo(999)

    # Test para actualizar el nombre de un equipo
    def test_actualizar_equipo(self, db):
        db.cargar_equipos([equipo_con_integrante])
        equipo_actualizado = db.actualizar_equipo(1, CrearEquipo(nombre="Nuevo Nombre"))

        assert equipo_actualizado.nombre == "Nuevo Nombre"
        assert equipo_actualizado.integrantes == [integrante_nidorina_reducido]
        assert equipo_actualizado.id == 1

    # Test para actualizar un equipo que no existe y verificar que lanza una excepción
    def test_actualizar_equipo_no_existente(self, db):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.actualizar_equipo(999, CrearEquipo(nombre="No Existe"))

    # Test para eliminar un equipo
    def test_eliminar_equipo(self, db):
        db.cargar_equipos([equipo_con_integrante])
        equipo_eliminado = db.eliminar_equipo(1)

        assert equipo_eliminado == equipo_con_integrante
        assert db.lista_equipos() == []

    # Test para eliminar un equipo que no existe y verificar que lanza una excepción
    def test_eliminar_equipo_no_existente(self, db):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.eliminar_equipo(999)

    # Test para eliminar un integrante de un equipo
    def test_eliminar_integrante(self, db):
        db.cargar_equipos([crear_equipo_con_integrante()])
        integrante_eliminado = db.eliminar_integrante(1, 1)

        assert integrante_eliminado == integrante_nidorina_reducido

    # Test para eliminar un integrante de un equipo que no existe y verificar que lanza una excepción
    def test_eliminar_integrante_equipo_no_existente(self, db):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(HTTPException, match="No existe el equipo con id 999"):
            db.eliminar_integrante(999, 1)

    # Test para eliminar un integrante que no existe en un equipo y verificar que lanza una excepción
    def test_eliminar_integrante_no_existente(self, db):
        db.cargar_equipos([equipo_con_integrante])

        with pytest.raises(
            HTTPException,
            match="No existe el integrante con id 999",
        ):
            db.eliminar_integrante(1, 999)

    # Test para listar varios equipos
    def test_lista_varios_equipos(self, db):
        equipo_dos = Equipo(id=2, nombre="Equipo Dos", integrantes=[])
        equipo_reducido_dos = EquipoReducido(
            id=2, nombre="Equipo Dos", cantidad_integrantes=0
        )

        db.cargar_equipos([crear_equipo_con_integrante(), equipo_dos])
        lista = db.lista_equipos()

        assert len(lista) == 2
        assert lista[0] == equipo_con_integrante_reducido
        assert lista[1] == equipo_reducido_dos

    # Test para agregar un integrante a un equipo
    def test_agregar_integrante(self, db):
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

    # Test para agregar un movimiento a un integrante
    def test_agregar_movimiento_integrante(self, db):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([crear_equipo_con_integrante()])
        db.cargar_movimientos([movimiento_arañazo])

        nuevo_movimiento = AgregarMovimiento(id_movimiento=10)
        movimiento_agregado = db.agregar_movimiento(1, 1, nuevo_movimiento)

        assert movimiento_agregado.id == 10

    # Test para agregar un movimiento inválido a un integrante y verificar que lanza una excepción
    def test_agregar_movimiento_integrante_invalido(self, db):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([crear_equipo_con_integrante()])

        movimiento_invalido = AgregarMovimiento(id_movimiento=9999)

        with pytest.raises(
            HTTPException,
            match="El movimiento con id",
        ):
            db.agregar_movimiento(1, 1, movimiento_invalido)

    # Test para editar un integrante de un equipo
    def test_editar_integrante_equipo(self, db):
        db.cargar_pokemons([nidorina])
        db.cargar_equipos([crear_equipo_con_integrante()])

        nueva_info = EditarIntegrante(apodo="Nuevo Apodo", movimientos=[10])
        integrante_editado = db.editar_integrante(1, 1, nueva_info)

        assert integrante_editado.apodo == "Nuevo Apodo"
        assert len(integrante_editado.movimientos) == 1
        assert integrante_editado.movimientos[0].id == 10

    # Test para editar un integrante y agregarle demasiados movimientos, verificando que lanza una excepción
    def test_editar_integrante_demasiados_movimientos(self, db):
        db.cargar_equipos([crear_equipo_con_integrante()])

        nueva_info = EditarIntegrante(apodo="Test", movimientos=[10, 11, 12, 13, 14])

        with pytest.raises(HTTPException, match="Has alcanzado el maximo"):
            db.editar_integrante(1, 1, nueva_info)
