from pydantic import BaseModel


class Tipo(BaseModel):
    id: int
    nombre: str


class TipoPokemon(BaseModel):
    id: int
    nombre: str
    debilidad: list[Tipo]
