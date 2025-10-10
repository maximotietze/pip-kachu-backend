from fastapi import APIRouter, status

from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.error import Error
from models.integrante import AgregarIntegrante, Integrante, EditarIntegrante
from models.movimiento import AgregarMovimiento, MovimientoReducido


router = APIRouter()


@router.get("")
def list(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()


@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def show(db: DBEquiposDep, id: int) -> Equipo:
    return db.mostrar_equipo(id)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_team(db: DBEquiposDep, equipo_a_crear: CrearEquipo) -> Equipo:
    return db.crear_equipo(equipo_a_crear)


@router.put(
    "/{id_equipo}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def actualizar(db: DBEquiposDep, id_equipo: int, cambiar_nombre: CrearEquipo):
    return db.modificar(id_equipo, cambiar_nombre)


@router.post("/{id}/integrantes")
def create(
    id: int, db: DBEquiposDep, integrante_nuevo: AgregarIntegrante
) -> Integrante:
    return db.agregar_integrante(id, integrante_nuevo)


@router.post("/{id_equipo}/integrantes/{id_integrante}/movimientos")
def create(
    id_equipo: int, id_integrante: int, movimiento: AgregarMovimiento, db: DBEquiposDep
) -> MovimientoReducido:
    return db.agregar_movimiento_integrante(id_equipo, id_integrante, movimiento)


@router.put("/{id_equipo}/integrantes/{id_integrante}")
def update(
    id_equipo: int,
    id_integrante: int,
    db: DBEquiposDep,
    nueva_informacion_integrante: EditarIntegrante,
) -> Integrante:
    return db.editar_integrante_equipo(
        id_equipo, id_integrante, nueva_informacion_integrante
    )
