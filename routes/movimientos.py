from models.movimiento import Movimiento, MovimientoReducido
from models.error import Error

from dependencies.sqlmodel import SessionDep
from dependencies.dependencies import DBMovimientosDep

from fastapi import APIRouter, status

router = APIRouter()


# Router para listar todos los movimientos
@router.get("")
def lista(db: DBMovimientosDep, session: SessionDep) -> list[MovimientoReducido]:
    return db.lista_movimientos(session)


# Router para mostrar un movimiento por id
@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def mostrar_movimiento(
    db: DBMovimientosDep, session: SessionDep, id: int
) -> Movimiento:
    return db.buscar_movimiento(session, id)
