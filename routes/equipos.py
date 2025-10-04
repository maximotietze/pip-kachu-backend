from fastapi import APIRouter, status

from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido

router = APIRouter()


@router.get("")
def lista(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()
