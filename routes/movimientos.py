from fastapi import APIRouter, status

from dependencies.dependencies import DBMovimientosDep
from models.movimiento import Movimiento, MovimientoReducido
from models.error import Error

router = APIRouter()


@router.get("/")
def lista(db: DBMovimientosDep) -> list[MovimientoReducido]:
    return db.lista_movimientos_reducido()


@router.get("/{id}")
def mostrar_movimiento(db: DBMovimientosDep, id: int) -> Movimiento | Error:
    return db.buscar_movimiento(id)

