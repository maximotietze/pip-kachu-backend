from models.movimiento import Movimiento, MovimientoReducido
from models.tipo import Tipo
from models.error import Error
from fastapi import HTTPException, status


class DBMovimientos:
    def __init__(self) -> None:
        self.movimientos = []

    def cargar_movimientos(self, movimientos: list[Movimiento]) -> None:
        self.movimientos = movimientos

    def buscar_movimiento(self, id) -> Movimiento:
        for movimiento in self.movimientos:
            if id == movimiento.id:
                return movimiento
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento no encontrado"
        )

    def lista_movimientos_reducido(self) -> list[MovimientoReducido]:
        movimientos_reducidos = []
        for movimiento in self.movimientos:
            movimiento_id = movimiento.id
            movimiento_name = movimiento.nombre
            movimiento_tipo = movimiento.tipo
            movimiento_category = movimiento.categoria
            movimiento_power = movimiento.potencia
            movimiento_accuracy = movimiento.precision
            movimiento_pp = movimiento.usos
            movimiento_effect = movimiento.efecto
            movimientos_reducidos.append(
                MovimientoReducido(
                    id=movimiento_id,
                    nombre=movimiento_name,
                    tipo=movimiento_tipo,
                    categoria=movimiento_category,
                    potencia=movimiento_power,
                    precision=movimiento_accuracy,
                    usos=movimiento_pp,
                    efecto=movimiento_effect,
                )
            )
        return movimientos_reducidos
