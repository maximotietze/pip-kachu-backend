import pytest
from fastapi import HTTPException

from database.equipo import DBEquipos
from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.integrante import Integrante, AgregarIntegrante, EditarIntegrante
from models.pokemon import PokemonReducido
from models.tipo import Tipo
from models.movimiento import MovimientoReducido, AgregarMovimiento

tipo_veneno = Tipo(id=4, nombre="Veneno")
tipo_normal = Tipo(id=1, nombre="Normal")

nidorina_reducido = PokemonReducido(
    id=30,
    nombre="nidorina",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
    tipos=[tipo_veneno],
)
arañazo = MovimientoReducido(
    id=10,
    nombre="Arañazo",
    tipo=tipo_normal,
    categoria="físico",
    potencia=40,
    precision=100,
    usos=35,
    efecto="Inflicts regular damage with no additional effect.",
)

integrante_nidorina = Integrante(
    id=1,
    apodo="Nina",
    pokemon=nidorina_reducido,
    movimientos=[arañazo],
)

equipo_test = Equipo(
    id=1,
    nombre="Equipo Prueba",
    integrantes=[integrante_nidorina],
)

equipo_reducido_test = EquipoReducido(
    id=1,
    nombre="Equipo Prueba",
    cantidad_integrantes=1,
)


@pytest.fixture
def db():
    return DBEquipos()


class TestDBEquipos:
    def test_lista_vacia(self, db):
        assert db.lista_equipos() == []

    def test_crear_equipo(self, db):
        crear_equipo = CrearEquipo(nombre="Equipo Nuevo")
        equipo_creado = db.crear_equipo(crear_equipo)

        assert equipo_creado.nombre == "Equipo Nuevo"
        assert equipo_creado.integrantes == []
        assert equipo_creado.id == 1

    def test_crear_equipo_duplicado(self, db):
        crear_equipo = CrearEquipo(nombre="Equipo Duplicado")
        db.crear_equipo(crear_equipo)

        with pytest.raises(
            HTTPException, match="El equipo nombre='Equipo Duplicado' ya existe"
        ):
            db.crear_equipo(crear_equipo)

    def test_cargar_y_listar_equipos(self, db):
        db.cargar_equipos([equipo_test])

        assert db.lista_equipos() == [equipo_reducido_test]

    def test_mostrar_equipo_valido(self, db):
        db.cargar_equipos([equipo_test])
        encontrado = db.mostrar_equipo(1)

        assert encontrado == equipo_test

    def test_mostrar_equipo_no_existente(self, db):
        db.cargar_equipos([equipo_test])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.mostrar_equipo(999)

    def test_eliminar_equipo(self, db):
        db.cargar_equipos([equipo_test])
        equipo_eliminado = db.eliminar_equipo(1)

        assert equipo_eliminado == equipo_test
        assert db.lista_equipos() == []

    def test_eliminar_equipo_no_existente(self, db):
        db.cargar_equipos([equipo_test])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.eliminar_equipo(999)

    def test_eliminar_integrante(self, db):
        db.cargar_equipos([equipo_test])
        integrante_eliminado = db.eliminar_integrante(1, 1)

        assert integrante_eliminado == integrante_nidorina

    def test_eliminar_integrante_equipo_no_existente(self, db):
        db.cargar_equipos([equipo_test])

        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.eliminar_integrante(999, 1)

    def test_eliminar_integrante_no_existente(self, db):
        db.cargar_equipos([equipo_test])

        with pytest.raises(
            HTTPException,
            match="El integrante con id 999 no se encontró en el equipo 1",
        ):
            db.eliminar_integrante(1, 999)

    def test_lista_varios_equipos(self, db):
        equipo2 = Equipo(id=2, nombre="Equipo Dos", integrantes=[])
        equipo_reducido2 = EquipoReducido(
            id=2, nombre="Equipo Dos", cantidad_integrantes=0
        )

        db.cargar_equipos([equipo_test, equipo2])
        lista = db.lista_equipos()

        assert len(lista) == 2
        assert lista[0] == equipo_reducido_test
        assert lista[1] == equipo_reducido2

    def test_agregar_integrante(self, db):
        equipo_vacio = Equipo(id=1, nombre="Equipo Test", integrantes=[])
        db.cargar_equipos([equipo_vacio])

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nidorina Test")
        integrante_agregado = db.agregar_integrante(1, nuevo_integrante)

        assert integrante_agregado.apodo == "Nidorina Test"
        assert integrante_agregado.pokemon.id == 30
        assert integrante_agregado.id == 1

    def test_agregar_integrante_pokemon_inexistente(self, db):
        equipo_vacio = Equipo(id=1, nombre="Equipo Test", integrantes=[])
        db.cargar_equipos([equipo_vacio])

        nuevo_integrante = AgregarIntegrante(id_pokemon=9999, apodo="Pokemon Falso")

        with pytest.raises(
            HTTPException, match="el ID:9999 no es valida para un pokemon existente"
        ):
            db.agregar_integrante(1, nuevo_integrante)

    def test_agregar_movimiento_integrante(self, db):
        db.cargar_equipos([equipo_test])

        nuevo_movimiento = AgregarMovimiento(id_movimiento=10)
        movimiento_agregado = db.agregar_movimiento_integrante(1, 1, nuevo_movimiento)

        assert movimiento_agregado.id == 10

    def test_agregar_movimiento_integrante_invalido(self, db):
        db.cargar_equipos([equipo_test])

        movimiento_invalido = AgregarMovimiento(id_movimiento=9999)

        with pytest.raises(
            HTTPException,
            match="El movimiento con id 9999 es invalido para el Pokemon con id 1",
        ):
            db.agregar_movimiento_integrante(1, 1, movimiento_invalido)

    def test_editar_integrante_equipo(self, db):
        db.cargar_equipos([equipo_test])

        nueva_info = EditarIntegrante(apodo="Nuevo Apodo", movimientos=[10])
        integrante_editado = db.editar_integrante_equipo(1, 1, nueva_info)

        assert integrante_editado.apodo == "Nuevo Apodo"
        assert len(integrante_editado.movimientos) == 1
        assert integrante_editado.movimientos[0].id == 10

    def test_editar_integrante_demasiados_movimientos(self, db):
        db.cargar_equipos([equipo_test])

        nueva_info = EditarIntegrante(apodo="Test", movimientos=[10, 11, 12, 13, 14])

        with pytest.raises(HTTPException, match="Mas de 4 movimientos ingresados"):
            db.editar_integrante_equipo(1, 1, nueva_info)
