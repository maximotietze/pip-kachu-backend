from fastapi import APIRouter, status

from dependencies.dependencies import DBTiposDep
from dependencies.sqlmodel import SessionDep

router = APIRouter()


@router.get("")
def listar_tipos(db: DBTiposDep, session: SessionDep):
    return db.lista_tipos(session)
