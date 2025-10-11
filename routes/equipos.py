from fastapi import APIRouter, status

from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.error import Error


router = APIRouter()


@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def show(db: DBEquiposDep, id: int) -> Equipo:
    return db.mostrar_equipo(id)


@router.get("")
def list(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()


@router.post("", status_code=status.HTTP_201_CREATED)
def create(db: DBEquiposDep, equipo_a_crear: CrearEquipo) -> Equipo:
    return db.crear_equipo(equipo_a_crear)


@router.put(
    "/{id_equipo}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def update(db: DBEquiposDep, id_equipo: int, cambiar_nombre: CrearEquipo):
    return db.modificar(id_equipo, cambiar_nombre)


@router.delete("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def delete_equipo(db: DBEquiposDep, id: int) -> Equipo:
    return db.eliminar_equipo(id)
