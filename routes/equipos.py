from models.integrante import (
    AgregarIntegrante,
    Integrante,
    IntegranteReducido,
    EditarIntegrante,
)
from models.equipo import Equipo, EquipoCompleto, EquipoReducido, CrearEquipo
from models.movimiento import AgregarMovimiento, MovimientoReducido
from models.error import Error

from dependencies.dependencies import DBEquiposDep
from dependencies.sqlmodel import SessionDep
from fastapi import APIRouter, status

router = APIRouter()


# Router para mostrar un equipo por id
@router.get("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def show_equipo(
    db: DBEquiposDep, equipo_id: int, session: SessionDep
) -> EquipoCompleto:
    return db.mostrar_equipo(equipo_id, session)


# Router para listar todos los equipos
@router.get("")
def list_equipos(db: DBEquiposDep, session: SessionDep) -> list[EquipoReducido]:
    return db.lista_equipos(session)


# Router para crear un nuevo equipo
@router.post("", status_code=status.HTTP_201_CREATED)
def create_equipo(
    db: DBEquiposDep, equipo_data: CrearEquipo, session: SessionDep
) -> Equipo:
    return db.crear_equipo(equipo_data, session)


# Router para actualizar el nombre de un equipo
@router.put(
    "/{equipo_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def update_equipo(
    db: DBEquiposDep, equipo_id: int, nuevo_nombre: CrearEquipo, session: SessionDep
):
    return db.actualizar_equipo(equipo_id, nuevo_nombre, session)


# Router para eliminar un equipo
@router.delete("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def delete_equipo(
    db: DBEquiposDep, equipo_id: int, session: SessionDep
) -> EquipoCompleto:
    return db.eliminar_equipo(equipo_id, session)


# Router para agregar un integrante a un equipo con su pokemon
@router.post("/{equipo_id}/integrantes", status_code=status.HTTP_201_CREATED)
def add_integrante(
    equipo_id: int,
    db: DBEquiposDep,
    integrante_data: AgregarIntegrante,
    session: SessionDep,
) -> IntegranteReducido:
    return db.agregar_integrante(equipo_id, integrante_data, session)


# Router para agregar un movimiento a un integrante de un equipo
@router.post(
    "/{equipo_id}/integrantes/{integrante_id}/movimientos",
    status_code=status.HTTP_201_CREATED,
)
def add_movimiento_integrante(
    equipo_id: int,
    integrante_id: int,
    movimiento_data: AgregarMovimiento,
    db: DBEquiposDep,
    session: SessionDep,
) -> MovimientoReducido:
    return db.agregar_movimiento(equipo_id, integrante_id, movimiento_data, session)


# Router que permite editar el nombre del integrante, y agregar o eliminar movimientos por lista
@router.put(
    "/{equipo_id}/integrantes/{integrante_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def update_integrante(
    equipo_id: int,
    integrante_id: int,
    db: DBEquiposDep,
    integrante_data: EditarIntegrante,
    session: SessionDep,
) -> Integrante:
    return db.editar_integrante(equipo_id, integrante_id, integrante_data, session)


# Router para eliminar un integrante de un equipo
@router.delete(
    "/{equipo_id}/integrantes/{integrante_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def delete_integrante(
    db: DBEquiposDep, equipo_id: int, integrante_id: int, session: SessionDep
) -> IntegranteReducido:
    return db.eliminar_integrante(equipo_id, integrante_id, session)
