from fastapi import APIRouter, status

from dependencies.dependencies import DBMovimientosDep
from models.movimiento import Movimiento

router = APIRouter()


@router.get("/")
def lista(db: DBMovimientosDep) -> list[Movimiento]:
    return db.lista_movimientos()
