from pydantic import BaseModel

# Clases relacionadas con las estadisticas de un pokemon


class Estadistica(BaseModel):
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    puntos_de_golpe: int
    velocidad: int
