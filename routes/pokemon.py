from fastapi import APIRouter, status

from dependencies.dependencies import DBPokemonsDep
from models.pokemon import Pokemon, PokemonReducido
from models.error import Error

router = APIRouter()


@router.get("/")
def lista(db: DBPokemonsDep) -> list[PokemonReducido]:
    return db.lista_pokemon_reducido()


@router.get("/{id}")
def mostrar_pokemon(db: DBPokemonsDep, id: int) -> Pokemon | Error:
    return db.buscar_pokemon(id)
