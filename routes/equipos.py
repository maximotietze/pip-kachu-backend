from fastapi import APIRouter, status

from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo

router = APIRouter()


@router.get("/")
def lista(db: DBEquiposDep) -> list[Equipo]:
    return db.lista_equipos()
