from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.error import Error
from fastapi import HTTPException, status
from itertools import count


_id_counter = count(1)


class DBEquipos:
    def __init__(self):
        self.equipos = []

    def cargar_equipos(self, equipos: list[Equipo]) -> None:
        self.equipos = equipos

    def crear_equipo(self, crear_equipo: CrearEquipo) -> Equipo:
        # revisa si ya existe un equipo con el mismo nombre
        for equipo in self.equipos:
            if equipo.nombre == crear_equipo.nombre:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo {crear_equipo} ya existe",
                )
        # crear un nuevo equipo con ID autoincremental
        nuevo_equipo = Equipo(nombre=crear_equipo.nombre)
        self.equipos.append(nuevo_equipo)
        return nuevo_equipo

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

    def mostrar_equipo(self, id: int) -> Equipo:
        for equipo in self.equipos:
            if id == equipo.id:
                return equipo
        raise (
            HTTPException(
                status_code=status.HTTP_404, detail=f"El equipo con id {id} no existe"
            )
        )

    def modificar(self, id: int, cambiar_nombre: CrearEquipo) -> Equipo:
        for equipo in self.equipos:
            if id == equipo.id:
                equipo.nombre = cambiar_nombre.nombre
                return equipo

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id} no existe",
        )
