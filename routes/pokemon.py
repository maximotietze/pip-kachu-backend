from fastapi import APIRouter, status

from dependencies.dependencies import DatabaseDep
from models.pokemon import Pokemon

router = APIRouter()


@router.get("/pokemon")
def lista(db: DatabaseDep) -> list[Pokemon]:
    return db.lista()
