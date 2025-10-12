from models.integrante import AgregarIntegrante, IntegranteReducido, EditarIntegrante
from models.equipo import Equipo, EquipoCompleto, EquipoReducido, CrearEquipo
from models.movimiento import AgregarMovimiento, MovimientoReducido
from models.error import Error

from dependencies.dependencies import DBEquiposDep

from fastapi import APIRouter, status

router = APIRouter()


# Router para mostrar un equipo por id
@router.get("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def show_equipo(db: DBEquiposDep, equipo_id: int) -> EquipoCompleto:
    return db.mostrar_equipo(equipo_id)


# Router para listar todos los equipos
@router.get("")
def list_equipos(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()


# Router para crear un nuevo equipo
@router.post("", status_code=status.HTTP_201_CREATED)
def create_equipo(db: DBEquiposDep, equipo_data: CrearEquipo) -> Equipo:
    return db.crear_equipo(equipo_data)


# Router para actualizar el nombre de un equipo
@router.put(
    "/{equipo_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def update_equipo(db: DBEquiposDep, equipo_id: int, nuevo_nombre: CrearEquipo):
    return db.actualizar_equipo(equipo_id, nuevo_nombre)


# Router para eliminar un equipo
@router.delete("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def delete_equipo(db: DBEquiposDep, equipo_id: int) -> Equipo:
    return db.eliminar_equipo(equipo_id)


# Router para agregar un integrante a un equipo con su pokemon
@router.post("/{equipo_id}/integrantes")
def add_integrante(
    equipo_id: int, db: DBEquiposDep, integrante_data: AgregarIntegrante
) -> IntegranteReducido:
    return db.agregar_integrante(equipo_id, integrante_data)


# Router para agregar un movimiento a un integrante de un equipo
@router.post("/{equipo_id}/integrantes/{integrante_id}/movimientos")
def add_movimiento_integrante(
    equipo_id: int,
    integrante_id: int,
    movimiento_data: AgregarMovimiento,
    db: DBEquiposDep,
) -> MovimientoReducido:
    return db.agregar_movimiento(equipo_id, integrante_id, movimiento_data)


# Router que permite editar el nombre del integrante, y agregar o eliminar movimientos por lista
@router.put("/{equipo_id}/integrantes/{integrante_id}")
def update_integrante(
    equipo_id: int,
    integrante_id: int,
    db: DBEquiposDep,
    integrante_data: EditarIntegrante,
) -> IntegranteReducido:
    return db.editar_integrante(equipo_id, integrante_id, integrante_data)


# Router para eliminar un integrante de un equipo
@router.delete(
    "/{equipo_id}/integrantes/{integrante_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def delete_integrante(
    db: DBEquiposDep, equipo_id: int, integrante_id: int
) -> IntegranteReducido:
    return db.eliminar_integrante(equipo_id, integrante_id)
