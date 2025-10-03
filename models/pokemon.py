from pydantic import BaseModel
from models.estadisticas import Estadistica


class Pokemon(BaseModel):
    id: int
    nombre: str
    imagen: str
    altura: float
    peso: float
    tipos: list | None
    estadisticas: Estadistica | None
    evoluciones: list | None
    movimientos_huevo: list | None
    movimientos_maquina: list | None
    movimientos_nivel: list | None


class TipoPokemon(BaseModel):
    id: int
    nombre: str
    debilidad: list
