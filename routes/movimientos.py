from fastapi import APIRouter, status

from dependencies.dependencies import DBMovimientosDep
from models.movimiento import Movimiento, MovimientoReducido
from models.error import Error

router = APIRouter()


@router.get("", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def lista(db: DBMovimientosDep) -> list[MovimientoReducido]:
    return db.lista_movimientos_reducido()


@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def mostrar_movimiento(db: DBMovimientosDep, id: int) -> Movimiento:
    return db.buscar_movimiento(id)
