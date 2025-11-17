from fastapi import APIRouter, status
from models.tipo import Tipo
from dependencies.dependencies import DBTiposDep
from dependencies.sqlmodel import SessionDep
from models.error import Error

router = APIRouter()


# Router para listar todos los tipos
@router.get("", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def listar_tipos(db: DBTiposDep, session: SessionDep) -> list[Tipo]:
    return db.lista_tipos(session)
