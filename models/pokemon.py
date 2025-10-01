from pydantic import BaseModel


class Tipo(BaseModel):
    id: int
    nombre: str


class Estadisticas(BaseModel):
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    puntos_de_golpe: int
    velocidad: int


class Evoluciones(BaseModel):
    id: int
    imagen: str
    nombre: str


class Movimientos(BaseModel):
    id: int
    nombre: str
    tipo: list[Tipo]
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str


class Pokemon(BaseModel):
    id: int
    nombre: str
    imagen: str
    altura: float
    peso: float
    tipo: list[Tipo]
    estadisticas: Estadisticas
    evoluciones: list[Evoluciones] | None = None
    movimientos_huevo: list[Movimientos] | None = None
    movimientos_huevo: list[Movimientos] | None = None
    movimientos_huevo: list[Movimientos] | None = None


class Equipo(BaseModel):
    id: int
    nombre: str
    integrantes: list[Pokemon]


class Error(BaseModel):
    detalle: str
