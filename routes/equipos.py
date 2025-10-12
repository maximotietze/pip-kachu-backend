from fastapi import APIRouter, status
from models.integrante import AgregarIntegrante, Integrante, EditarIntegrante
from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoCompleto, EquipoReducido, CrearEquipo
from models.error import Error
from models.integrante import (
    AgregarIntegrante,
    Integrante,
    IntegranteReducido,
    EditarIntegrante,
)
from models.pokemon import Pokemon, PokemonReducido
from models.movimiento import AgregarMovimiento, MovimientoReducido

router = APIRouter()


@router.get("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def show_equipo(db: DBEquiposDep, equipo_id: int) -> EquipoCompleto:
    return db.mostrar_equipo(equipo_id)


@router.get("")
def list_equipos(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_equipo(db: DBEquiposDep, equipo_data: CrearEquipo) -> Equipo:
    return db.crear_equipo(equipo_data)


@router.put(
    "/{equipo_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def update_equipo(db: DBEquiposDep, equipo_id: int, nuevo_nombre: CrearEquipo):
    return db.actualizar_equipo(equipo_id, nuevo_nombre)


@router.delete("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def delete_equipo(db: DBEquiposDep, equipo_id: int) -> Equipo:
    return db.eliminar_equipo(equipo_id)


@router.post("/{equipo_id}/integrantes")
def add_integrante(
    equipo_id: int, db: DBEquiposDep, integrante_data: AgregarIntegrante
) -> IntegranteReducido:
    return db.agregar_integrante(equipo_id, integrante_data)


@router.post("/{equipo_id}/integrantes/{integrante_id}/movimientos")
def add_movimiento_integrante(
    equipo_id: int,
    integrante_id: int,
    movimiento_data: AgregarMovimiento,
    db: DBEquiposDep,
) -> MovimientoReducido:
    return db.agregar_movimiento(equipo_id, integrante_id, movimiento_data)


@router.put("/{equipo_id}/integrantes/{integrante_id}")
def update_integrante(
    equipo_id: int,
    integrante_id: int,
    db: DBEquiposDep,
    integrante_data: EditarIntegrante,
) -> IntegranteReducido:
    return db.editar_integrante(equipo_id, integrante_id, integrante_data)


@router.delete(
    "/{equipo_id}/integrantes/{integrante_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def delete_integrante(
    db: DBEquiposDep, equipo_id: int, integrante_id: int
) -> IntegranteReducido:
    return db.eliminar_integrante(equipo_id, integrante_id)
