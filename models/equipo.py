from pydantic import BaseModel
from models.integrante import Integrante


class Equipo(BaseModel):
    id: int
    nombre: str
    integrantes: list[Integrante]


class EquipoReducido(BaseModel):
    id: int
    nombre: str
    cantidad_integrantes: int


class CrearEquipo(BaseModel):
    nombre: str
