from models.equipo import Equipo, EquipoReducido
from models.pokemon import Pokemon
from models.movimiento import Movimiento
from models.error import Error
from fastapi import HTTPException, status


class DBEquipos:
    def __init__(self):
        self.equipos = []
        self.pokemons = []
        self.movimientos = []

    def cargar_equipos(self, equipos: list[Equipo]) -> None:
        self.equipos = equipos

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None:
        self.pokemons = pokemons

    def cargar_movimientos(self, movimientos: list[Movimiento]) -> None:
        self.movimientos = movimientos

    def crear_equipo(self, nombre_equipo) -> Equipo:
        for equipo in self.equipos:
            if equipo.nombre == nombre_equipo:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo {nombre_equipo} ya existe",
                )
        id_equipo = len(self.equipos) + 1
        nuevo_equipo = Equipo(id=id_equipo, nombre=nombre_equipo, integrantes=[])
        self.equipos.append(nuevo_equipo)
        return Equipo(id=id_equipo, nombre=nombre_equipo, integrantes=[])

    def lista_equipos(self) -> list[EquipoReducido]:
        equipos_reducidos = []
        for equipo in self.equipos:
            id_equipo = equipo.id
            nombre_equipo = equipo.nombre
            cantidad_integrantes_equipo = len(equipo.integrantes)
            equipos_reducidos.append(
                EquipoReducido(
                    id=id_equipo,
                    nombre=nombre_equipo,
                    cantidad_integrantes=cantidad_integrantes_equipo,
                )
            )
        return equipos_reducidos
