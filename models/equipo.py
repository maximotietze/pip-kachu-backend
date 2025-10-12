from pydantic import BaseModel
from models.integrante import Integrante, IntegranteReducido


class EquipoCompleto(BaseModel):
    id: int
    nombre: str
    integrantes: list[Integrante]


class Equipo(BaseModel):
    id: int
    nombre: str
    integrantes: list[IntegranteReducido]


class EquipoReducido(BaseModel):
    id: int
    nombre: str
    cantidad_integrantes: int


class CrearEquipo(BaseModel):
    nombre: str
