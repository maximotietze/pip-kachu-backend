from models.pokemon import Pokemon, PokemonReducido
from models.error import Error

from fastapi import APIRouter, status

from dependencies.dependencies import DBPokemonsDep
from dependencies.sqlmodel import SessionDep

router = APIRouter()


# Router para mostrar un pokemon por id
@router.get("/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def mostrar_pokemon(db: DBPokemonsDep, id: int, session: SessionDep) -> Pokemon:
    return db.buscar_pokemon(session, id)


@router.get("")
def listar_pokemons(db: DBPokemonsDep, session: SessionDep) -> list[PokemonReducido]:
    return db.lista_pokemons(session)


# Router para listar todos los pokemons o filtrar por tipo y/o nombre parcial
@router.get("dasdasdas")
def filtrar_pokemon(
    db: DBPokemonsDep, tipo: int | None = None, nombre_parcial: str | None = None
) -> list[PokemonReducido]:
    if tipo is None and nombre_parcial is None:
        return db.lista_pokemons_reducido()  # type: ignore
    else:
        return db.filtrar_pokemons(tipo=tipo, nombre_parcial=nombre_parcial)
