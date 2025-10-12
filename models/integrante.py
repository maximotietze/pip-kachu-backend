from pydantic import BaseModel
from models.pokemon import PokemonReducido, PokemonIntegrante
from models.movimiento import MovimientoReducido

# Clases relacionadas con los integrantes de un equipo


class Integrante(BaseModel):
    id: int
    apodo: str
    pokemon: PokemonIntegrante
    movimientos: list[MovimientoReducido]


class IntegranteReducido(BaseModel):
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
