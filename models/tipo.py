from pydantic import BaseModel

# Clases relacionadas con los tipos de un pokemon y movimiento


class Tipo(BaseModel):
    id: int
    nombre: str


class TipoPokemon(BaseModel):
    id: int
    nombre: str
    debilidad: list[Tipo]
