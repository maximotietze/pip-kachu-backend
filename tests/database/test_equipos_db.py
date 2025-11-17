import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database.equipo import DBEquipos
from models.tablas import (
    Equipo as EquipoTabla,
    Integrante as IntegranteTabla,
    Pokemon as PokemonTabla,
    Tipo,
    PokemonTipo,
    Estadistica,
    Movimiento,
    IntegranteMovimiento,
    PokemonMovimiento,
)
from models.equipo import CrearEquipo
from models.integrante import AgregarIntegrante, EditarIntegrante
from models.movimiento import AgregarMovimiento


@pytest.fixture
def db():
    return DBEquipos()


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
def tipo_veneno(session: Session):
    tipo = Tipo(id=4, nombre="Veneno")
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
def nidorina_tipo(session: Session, nidorina, tipo_veneno):
    pokemon_tipo = PokemonTipo(pokemon_id=30, tipo_id_1=4, tipo_id_2=None)
    session.add(pokemon_tipo)
    session.commit()
    return pokemon_tipo


@pytest.fixture
def integrante_nidorina(session: Session, equipo_prueba, nidorina):
    integrante = IntegranteTabla(
        id=1,
        apodo="Nina",
        pokemon_id=30,
        equipo_id=1,
    )
    session.add(integrante)
    session.commit()
    return integrante


@pytest.fixture
def equipo_prueba(session: Session):
    equipo = EquipoTabla(
        equipo_id=1,
        nombre="Equipo Prueba",
    )
    session.add(equipo)
    session.commit()
    return equipo


@pytest.fixture
def integrante_movimiento(
    session: Session,
    integrante_nidorina,
    movimiento_arañazo,
    estadisticas_nidorina,
    nidorina_tipo,
):
    integrante_mov = IntegranteMovimiento(
        id_movimiento=10,
        id_integrante=1,
    )
    session.add(integrante_mov)
    session.commit()
    return integrante_mov


class TestDBEquipos:
    def test_lista_vacia(self, session: Session, db: DBEquipos):
        assert db.lista_equipos(session) == []

    def test_cargar_y_listar(
        self,
        session: Session,
        db: DBEquipos,
        integrante_nidorina,
    ):
        lista = db.lista_equipos(session)
        assert len(lista) == 1
        assert lista[0].nombre == "Equipo Prueba"
        assert lista[0].id == 1
        assert lista[0].cantidad_integrantes == 1

    def test_crear_equipo(self, session: Session, db: DBEquipos):
        crear_equipo = CrearEquipo(nombre="Equipo Nuevo")
        equipo_creado = db.crear_equipo(crear_equipo, session)

        assert equipo_creado.nombre == "Equipo Nuevo"
        assert equipo_creado.integrantes == []
        assert equipo_creado.id == 1

    def test_crear_equipo_duplicado(self, session: Session, db: DBEquipos):
        crear_equipo = CrearEquipo(nombre="Equipo Duplicado")
        db.crear_equipo(crear_equipo, session)

        with pytest.raises(HTTPException, match="El equipo Equipo Duplicado ya existe"):
            db.crear_equipo(crear_equipo, session)

    def test_mostrar_equipo_valido(
        self,
        session: Session,
        db: DBEquipos,
        integrante_movimiento,
    ):
        encontrado = db.mostrar_equipo(1, session)

        assert encontrado.id == 1
        assert encontrado.nombre == "Equipo Prueba"
        assert len(encontrado.integrantes) == 1
        assert encontrado.integrantes[0].apodo == "Nina"
        assert encontrado.integrantes[0].pokemon.id == 30
        assert encontrado.integrantes[0].pokemon.nombre == "nidorina"

    def test_mostrar_equipo_no_existente(self, session: Session, db: DBEquipos):
        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.mostrar_equipo(999, session)

    def test_actualizar_equipo(self, session: Session, db: DBEquipos):
        crear = CrearEquipo(nombre="Equipo Original")
        db.crear_equipo(crear, session)

        equipo_actualizado = db.actualizar_equipo(
            1, CrearEquipo(nombre="Nuevo Nombre"), session
        )

        assert equipo_actualizado.nombre == "Nuevo Nombre"
        assert equipo_actualizado.id == 1

    def test_actualizar_equipo_no_existente(self, session: Session, db: DBEquipos):
        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.actualizar_equipo(999, CrearEquipo(nombre="No Existe"), session)

    def test_eliminar_equipo(self, session: Session, db: DBEquipos):
        crear = CrearEquipo(nombre="Equipo a Eliminar")
        db.crear_equipo(crear, session)

        equipo_eliminado = db.eliminar_equipo(1, session)

        assert equipo_eliminado.nombre == "Equipo a Eliminar"
        assert db.lista_equipos(session) == []

    def test_eliminar_equipo_no_existente(self, session: Session, db: DBEquipos):
        with pytest.raises(HTTPException, match="El equipo con id 999 no existe"):
            db.eliminar_equipo(999, session)

    def test_lista_varios_equipos(self, session: Session, db: DBEquipos):
        db.crear_equipo(CrearEquipo(nombre="Equipo Uno"), session)
        db.crear_equipo(CrearEquipo(nombre="Equipo Dos"), session)

        lista = db.lista_equipos(session)

        assert len(lista) == 2
        assert lista[0].nombre == "Equipo Uno"
        assert lista[0].cantidad_integrantes == 0
        assert lista[1].nombre == "Equipo Dos"
        assert lista[1].cantidad_integrantes == 0

    def test_agregar_integrante(
        self,
        session: Session,
        db: DBEquipos,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nidorina Test")
        integrante_agregado = db.agregar_integrante(1, nuevo_integrante, session)

        assert integrante_agregado.apodo == "Nidorina Test"
        assert integrante_agregado.pokemon.id == 30
        assert integrante_agregado.pokemon.nombre == "nidorina"

    def test_agregar_integrante_pokemon_inexistente(
        self, session: Session, db: DBEquipos
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        nuevo_integrante = AgregarIntegrante(id_pokemon=9999, apodo="Pokemon Falso")

        with pytest.raises(HTTPException, match="No existe el pokemon"):
            db.agregar_integrante(1, nuevo_integrante, session)

    def test_agregar_integrante_equipo_lleno(
        self,
        session: Session,
        db: DBEquipos,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        for i in range(6):
            nuevo_integrante = AgregarIntegrante(
                id_pokemon=30, apodo=f"Integrante {i+1}"
            )
            db.agregar_integrante(1, nuevo_integrante, session)

        integrante_extra = AgregarIntegrante(id_pokemon=30, apodo="Integrante 7")
        with pytest.raises(HTTPException, match="ya tiene 6 integrantes"):
            db.agregar_integrante(1, integrante_extra, session)

    def test_agregar_integrante_apodo_duplicado(
        self,
        session: Session,
        db: DBEquipos,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        primer_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nina")
        db.agregar_integrante(1, primer_integrante, session)

        segundo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nina")
        with pytest.raises(HTTPException, match="ya tiene un integrante con apodo"):
            db.agregar_integrante(1, segundo_integrante, session)

    def test_eliminar_integrante(
        self,
        session: Session,
        db: DBEquipos,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nina")
        agregado = db.agregar_integrante(1, nuevo_integrante, session)

        integrante_eliminado = db.eliminar_integrante(1, agregado.id, session)

        assert integrante_eliminado.apodo == "Nina"

    def test_eliminar_integrante_equipo_no_existente(
        self, session: Session, db: DBEquipos
    ):
        with pytest.raises(HTTPException, match="No existe el equipo"):
            db.eliminar_integrante(999, 1, session)

    def test_eliminar_integrante_no_existente(self, session: Session, db: DBEquipos):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        with pytest.raises(HTTPException, match="No existe el integrante"):
            db.eliminar_integrante(1, 999, session)

    def test_agregar_movimiento_integrante(
        self,
        session: Session,
        db: DBEquipos,
        movimiento_arañazo,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        pokemon_movimiento = PokemonMovimiento(pokemon_id=30, move_id=10, method_id=1)
        session.add(pokemon_movimiento)
        session.commit()

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nina")
        agregado = db.agregar_integrante(1, nuevo_integrante, session)

        nuevo_movimiento = AgregarMovimiento(id_movimiento=10)
        movimiento_agregado = db.agregar_movimiento(
            1, agregado.id, nuevo_movimiento, session
        )

        assert movimiento_agregado.id == 10
        assert movimiento_agregado.nombre == "Arañazo"

    def test_agregar_movimiento_invalido(
        self,
        session: Session,
        db: DBEquipos,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nina")
        agregado = db.agregar_integrante(1, nuevo_integrante, session)

        movimiento_invalido = AgregarMovimiento(id_movimiento=9999)
        with pytest.raises(HTTPException, match="No existe"):
            db.agregar_movimiento(1, agregado.id, movimiento_invalido, session)

    def test_editar_integrante(
        self,
        session: Session,
        db: DBEquipos,
        movimiento_arañazo,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        pokemon_movimiento = PokemonMovimiento(pokemon_id=30, move_id=10, method_id=1)
        session.add(pokemon_movimiento)
        session.commit()

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Apodo Original")
        agregado = db.agregar_integrante(1, nuevo_integrante, session)

        nueva_info = EditarIntegrante(apodo="Nuevo Apodo", movimientos=[10])
        integrante_editado = db.editar_integrante(1, agregado.id, nueva_info, session)

        assert integrante_editado.apodo == "Nuevo Apodo"
        assert len(integrante_editado.movimientos) == 1
        assert integrante_editado.movimientos[0].id == 10

    def test_editar_integrante_demasiados_movimientos(
        self,
        session: Session,
        db: DBEquipos,
        estadisticas_nidorina,
    ):
        db.crear_equipo(CrearEquipo(nombre="Equipo Test"), session)

        nuevo_integrante = AgregarIntegrante(id_pokemon=30, apodo="Nina")
        agregado = db.agregar_integrante(1, nuevo_integrante, session)

        nueva_info = EditarIntegrante(apodo="Test", movimientos=[10, 11, 12, 13, 14])
        with pytest.raises(HTTPException, match="maximo"):
            db.editar_integrante(1, agregado.id, nueva_info, session)
