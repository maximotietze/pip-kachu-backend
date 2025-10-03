from pydantic import BaseModel


class Movimiento(BaseModel):
    id: int
    nombre: str
    tipo: list
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str
    pokemon_por_huevo: list
    pokemon_por_nivel: list
    pokemon_por_maquina: list
