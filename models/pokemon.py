from models.estadisticas import Estadistica
from models.tipo import Tipo, PokemonTipo
from models.movimiento import MovimientoReducido
from sqlmodel import SQLModel, Field, Relationship
from pydantic import BaseModel

# Clases relacionadas con los pokemons


class PokemonReducido(SQLModel, table=False):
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


class PokemonFalopa(SQLModel):
    id: int
    nombre: str
    imagen: str
    altura: float
    peso: float
    tipos: list[Tipo]
    estadisticas: Estadistica
    evoluciones: list[PokemonEvolucion]
    movimientos_huevo: list[MovimientoReducido]
    movimientos_maquina: list[MovimientoReducido]
    movimientos_nivel: list[MovimientoReducido]


class Pokemon(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True)
    pokemon_nombre: str
    pokemon_imagen: str
    pokemon_altura: float
    pokemon_peso: float
    tipos: list["Tipo"] = Relationship(link_model=PokemonTipo)
