from pydantic import BaseModel, Field
from models.estadisticas import Estadistica
from models.tipo import Tipo, TipoPokemon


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


class PokemonMovimiento(BaseModel):
    id: int
    imagen: str
    nombre: str
    altura: float
    peso: float


class PokemonEvolucion(BaseModel):
    id: int
    imagen: str
    nombre: str


from models.movimiento import MovimientoReducido


class Pokemon(BaseModel):
    id: int
    nombre: str
    imagen: str
    altura: float
    peso: float
    tipos: list[TipoPokemon]
    estadisticas: Estadistica
    evoluciones: list[PokemonEvolucion] = Field(default_factory=list)
    movimientos_huevo: list[MovimientoReducido]
    movimientos_maquina: list[MovimientoReducido]
    movimientos_nivel: list[MovimientoReducido]
