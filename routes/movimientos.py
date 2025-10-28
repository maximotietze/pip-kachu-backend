from models.movimiento import Movimiento, MovimientoReducido
from dependencies.sqlmodel import SessionDep
from dependencies.dependencies import DBMovimientosDep

from fastapi import APIRouter

router = APIRouter()


# Router para listar todos los movimientos
@router.get("")
def lista(db: DBMovimientosDep, session: SessionDep) -> list[MovimientoReducido]:
    return db.lista_movimientos_tabla(session)


# Router para mostrar un movimiento por id
@router.get("/{id}")
def mostrar_movimiento(db: DBMovimientosDep, session: SessionDep, id: int):
    return db.buscar_movimiento_tabla(session, id)
