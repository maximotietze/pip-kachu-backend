from models.pokemon import Pokemon, PokemonReducido, FiltroPokemon
from models.error import Error
from typing import Annotated

from fastapi import APIRouter, status, Query

from dependencies.dependencies import DBPokemonsDep
from dependencies.sqlmodel import SessionDep

router = APIRouter()


# Router para mostrar un pokemon por id
@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def mostrar_pokemon(db: DBPokemonsDep, id: int, session: SessionDep) -> Pokemon:
    return db.buscar_pokemon(session, id)


# Router para listar todos los pokemons y filtrar pokemons
@router.get("", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def listar_pokemons(
    session: SessionDep, db: DBPokemonsDep, filtros: Annotated[FiltroPokemon, Query()]
) -> list[PokemonReducido]:
    filtro = filtros.model_dump(exclude={"limit", "offset"}, exclude_none=True)
    if not filtro:
        return db.lista_pokemons(session, filtros)
    return db.filtrar_pokemons(session, filtros)
