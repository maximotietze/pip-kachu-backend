from pydantic import BaseModel
from models.tipo import Tipo

# Clases relacionadas con los movimientos de un pokemon y integrante


class PokemonMovimiento(BaseModel):
    id: int
    imagen: str
    nombre: str
    altura: float
    peso: float


class Movimiento(BaseModel):
    id: int
    nombre: str
    tipo: Tipo
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str
    pokemon_por_huevo: list[PokemonMovimiento]
    pokemon_por_nivel: list[PokemonMovimiento]
    pokemon_por_maquina: list[PokemonMovimiento]


class MovimientoReducido(BaseModel):
    id: int
    nombre: str
    tipo: Tipo
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str


class AgregarMovimiento(BaseModel):
    id_movimiento: int
