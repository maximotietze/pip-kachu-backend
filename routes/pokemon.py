from fastapi import APIRouter, status

from dependencies.dependencies import DBPokemonsDep
from models.pokemon import Pokemon

router = APIRouter()


@router.get("/")
def lista(db: DBPokemonsDep) -> list[Pokemon]:
    return db.lista_pokemon()
