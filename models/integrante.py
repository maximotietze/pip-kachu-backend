from pydantic import BaseModel
from models.pokemon import PokemonIntegrante, PokemonReducido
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
