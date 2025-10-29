from fastapi import APIRouter
from models.tipo import Tipo

from dependencies.dependencies import DBTiposDep
from dependencies.sqlmodel import SessionDep

router = APIRouter()


@router.get("")
def listar_tipos(db: DBTiposDep, session: SessionDep) -> list[Tipo]:
    return db.lista_tipos(session)
