from typing import Annotated

from fastapi import Depends

from database.pokemon import DBPokemons
from database.movimiento import DBMovimientos
from database.equipo import DBEquipos

__database_instance_pokemons = None
__database_instance_movimientos = None
__database_instance_equipos = None

# Inicializa las instancias de las bases de datos


def init_dep() -> None:
    global __database_instance_pokemons
    __database_instance_pokemons = DBPokemons()

    global __database_instance_movimientos
    __database_instance_movimientos = DBMovimientos()

    global __database_instance_equipos
    __database_instance_equipos = DBEquipos()


def get_database_pokemons() -> DBPokemons:
    global __database_instance_pokemons
    if __database_instance_pokemons is None:
        msg = "DB instance not initialized."
        raise RuntimeError(msg)
    return __database_instance_pokemons


def get_database_movimientos() -> DBMovimientos:
    global __database_instance_movimientos
    if __database_instance_movimientos is None:
        msg = "DB instance not initialized."
        raise RuntimeError(msg)
    return __database_instance_movimientos


def get_database_equipos() -> DBEquipos:
    global __database_instance_equipos
    if __database_instance_equipos is None:
        msg = "DB instance not initialized."
        raise RuntimeError(msg)
    return __database_instance_equipos


DBPokemonsDep = Annotated[DBPokemons, Depends(get_database_pokemons)]
DBMovimientosDep = Annotated[DBMovimientos, Depends(get_database_movimientos)]
DBEquiposDep = Annotated[DBEquipos, Depends(get_database_equipos)]
