from pydantic import BaseModel
from sqlmodel import SQLModel, Field, Relationship

# Clases relacionadas con las estadisticas de un pokemon


class Estadistica(SQLModel):
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    puntos_de_golpe: int
    velocidad: int


class EstadisticaTabla(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True, foreign_key="Pokemon.pokemon_id")
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    puntos_de_golpe: int
    velocidad: int
