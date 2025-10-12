from pydantic import BaseModel
<<<<<<< HEAD
from models.pokemon import PokemonReducido
=======
from models.pokemon import PokemonIntegrante, PokemonReducido
>>>>>>> deda278c640beb8e22043ad66461064a2e30fd78
from models.movimiento import Movimiento, MovimientoReducido


class Integrante(BaseModel):
    id: int
    apodo: str
    pokemon: PokemonReducido
    movimientos: list[MovimientoReducido]


class AgregarIntegrante(BaseModel):
    id_pokemon: int
    apodo: str


class EditarIntegrante(BaseModel):
    apodo: str
    movimientos: list[int]
