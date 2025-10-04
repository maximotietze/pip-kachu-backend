from models.equipo import Equipo, EquipoReducido
from models.error import Error
from fastapi import HTTPException, status


class DBEquipos:
    # no tiene uso ahora y esta mal, ignorar
    def __init__(self):
        self.equipos = []

    def agregar_equipo(self, nombre_equipo) -> Equipo:
        for equipo in self.equipos:
            if equipo.nombre == nombre_equipo:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo {nombre_equipo} ya existe",
                )
        id_equipo = len(self.equipos) + 1
        return Equipo(id=id_equipo, nombre=nombre_equipo, integrantes=[])

    def cargar_equipos(self, equipos: list[EquipoReducido]) -> None:
        self.equipos = equipos

    def lista_equipos(self) -> list[EquipoReducido]:
        return self.equipos
