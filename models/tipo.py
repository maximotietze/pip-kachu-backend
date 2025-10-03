from pydantic import BaseModel


class Tipo(BaseModel):
    id: int
    nombre: str


class Error(BaseModel):
    detalle: str
