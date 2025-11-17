from models.movimiento import Movimiento, MovimientoReducido
from models.error import Error
from models.movimiento import FiltroMovimiento

from typing import Annotated

from dependencies.sqlmodel import SessionDep
from dependencies.dependencies import DBMovimientosDep

from fastapi import Query
from fastapi import APIRouter, status

router = APIRouter()


# Router para listar todos los movimientos y filtrar movimientos
@router.get("", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def listar_movimientos(
    session: SessionDep,
    db: DBMovimientosDep,
    filtros: Annotated[FiltroMovimiento, Query()],
) -> list[MovimientoReducido]:

    filtro = filtros.model_dump(exclude={"limit", "offset"}, exclude_none=True)

    if not filtro:
        return db.lista_movimientos(session, filtros)

    return db.filtrar_movimientos(session, filtros)


# Router para mostrar un movimiento por id
@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def mostrar_movimiento(
    db: DBMovimientosDep, session: SessionDep, id: int
) -> Movimiento:
    return db.buscar_movimiento(session, id)
