from fastapi import APIRouter, status

from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido
from models.error import Error

router = APIRouter()


@router.get("")
def lista(db: DBEquiposDep,responses={status.HTTP_404_NOT_FOUND: {"model": Error}}) -> list[EquipoReducido]:
    return db.lista_equipos()
