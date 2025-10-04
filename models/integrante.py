from pydantic import BaseModel
from models.pokemon import PokemonIntegrante
from models.movimiento import Movimiento


class Integrante(BaseModel):
    id: int
    apodo: str
    pokemon: PokemonIntegrante
    movimientos: list[Movimiento]
