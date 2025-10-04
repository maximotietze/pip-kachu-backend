from pydantic import BaseModel
from models.pokemon import PokemonMovimiento
from models.tipo import Tipo


class Movimiento(BaseModel):
    id: int
    nombre: str
    tipo: list[Tipo]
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
    tipo: list[Tipo]
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str


class AgregarMovimiento(BaseModel):
    id_movimiento: int
