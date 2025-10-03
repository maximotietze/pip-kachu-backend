from models.pokemon import Pokemon
from models.movimiento import Movimiento
from models.equipo import Equipo, EquipoReducido
from models.error import Error


class DBPokemons:
    def __init__(self) -> None:
        self.pokemons = []

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None:
        self.pokemons = pokemons

    def lista_pokemon(self) -> list[Pokemon]:
        return self.pokemons


class DBMovimientos:
    def __init__(self) -> None:
        self.movimientos = []

    def cargar_movimientos(self, movimientos: list[Movimiento]) -> None:
        self.movimientos = movimientos

    def lista_movimientos(self) -> list[Movimiento]:
        return self.movimientos


class DBEquipos:
    def __init__(self):
        self.equipos = []

    def agregar_equipo(self, nombre_equipo, cantidad) -> Equipo | Error:
        for equipo in self.equipos:
            if equipo.nombre == nombre_equipo:
                return Error(detalle=f"El equipo {nombre_equipo} ya existe")
        id_equipo = len(self.equipos) + 1
        return Equipo(id=id_equipo, nombre=nombre_equipo, integrantes=[])

    def cargar_equipos(self, equipos: list[Equipo]) -> None:
        self.equipos = equipos

    def lista_equipos(self) -> list[Equipo]:
        return self.equipos
