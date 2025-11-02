from models.estadisticas import Estadistica
from models.tipo import Tipo, TipoPokemon
from models.movimiento import MovimientoReducido
from sqlmodel import SQLModel, Field

from pydantic import BaseModel

# Clases relacionadas con los pokemons


class PokemonReducido(BaseModel):
    id: int
    nombre: str
    imagen: str
    tipos: list[Tipo]


class PokemonIntegrante(BaseModel):
    id: int
    imagen: str
    nombre: str
    estadisticas: Estadistica
    tipos: list[Tipo]


class PokemonEvolucion(BaseModel):
    id: int
    imagen: str
    nombre: str


class Pokemon(BaseModel):
    id: int
    nombre: str
    imagen: str
    altura: float
    peso: float
    tipos: list[TipoPokemon]
    estadisticas: Estadistica
    evoluciones: list[PokemonEvolucion]
    movimientos_huevo: list[MovimientoReducido]
    movimientos_maquina: list[MovimientoReducido]
    movimientos_nivel: list[MovimientoReducido]


class FiltroPokemon(SQLModel):
    tipo: int | None = None
    nombre_parcial: str | None = None
    min_stat: int | None = None
    limit: int = Field(50, gt=0, le=50)
    offset: int = Field(0, ge=0)
