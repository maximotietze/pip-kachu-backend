from pydantic import BaseModel, Field
from itertools import count
from models.integrante import Integrante

# contador global de IDs
_id_counter = count(1)


class Equipo(BaseModel):
    id: int = Field(default_factory=lambda: next(_id_counter))
    nombre: str
    integrantes: list[Integrante] = []


class EquipoReducido(BaseModel):
    id: int
    nombre: str
    cantidad_integrantes: int


class CrearEquipo(BaseModel):
    nombre: str


class ActualizarEquipo(BaseModel):
    nombre: str | None = None
    integrantes: list[Integrante] | None = None


