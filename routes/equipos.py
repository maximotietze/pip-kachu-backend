from fastapi import APIRouter, status

from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.error import Error
from models.integrante import AgregarIntegrante, Integrante

router = APIRouter()


@router.get("")
def list(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()


@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def show(db: DBEquiposDep, id: int) -> Equipo:
    return db.mostrar_equipo(id)


@router.post("/{id}/integrantes")
def create(
    id: int, db: DBEquiposDep, integrante_nuevo: AgregarIntegrante
) -> Integrante:
    return db.agregar_integrante(id, integrante_nuevo)


@router.post("", status_code=status.HTTP_201_CREATED)
def create(db: DBEquiposDep, equipo_a_crear: CrearEquipo) -> Equipo:
    return db.crear_equipo(equipo_a_crear)


@router.delete("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def delete_equipo(db: DBEquiposDep, id: int) -> Equipo:
    return db.eliminar_equipo(id)


@router.delete(
    "/{id}/integrantes/{integrante_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def delete_integrante(db: DBEquiposDep, id: int, integrante_id: int) -> Integrante:
    return db.eliminar_integrante(id, integrante_id)
