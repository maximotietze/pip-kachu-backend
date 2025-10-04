from fastapi import APIRouter, status

from dependencies.dependencies import DBPokemonsDep
from models.pokemon import Pokemon, PokemonReducido
from models.error import Error

router = APIRouter()


@router.get("/")
def lista(db: DBPokemonsDep) -> list[PokemonReducido]:
    return db.lista_pokemon_reducido()


@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def mostrar_pokemon(db: DBPokemonsDep, id: int) -> Pokemon:
    return db.buscar_pokemon(id)
