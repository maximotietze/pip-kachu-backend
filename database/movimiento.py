from models.movimiento import Movimiento, MovimientoReducido
from models.error import Error


class DBMovimientos:
    def __init__(self) -> None:
        self.movimientos = []

    def cargar_movimientos(self, movimientos: list[Movimiento]) -> None:
        self.movimientos = movimientos

    def buscar_movimiento(self, id) -> Movimiento | Error:
        for movimiento in self.movimientos:
            if id == movimiento.id:
                return movimiento
        return Error(detalle="Movimiento no encontrado")

    def lista_movimientos_reducido(self) -> list[MovimientoReducido]:
        movimientos_reducidos = []
        for movimiento in self.movimientos:
            movimiento_id = movimiento.id
            movimiento_name = movimiento.nombre
            movimiento_category = movimiento.categoria
            movimiento_power = movimiento.potencia
            movimiento_accuracy = movimiento.precision
            movimiento_pp = movimiento.usos
            movimiento_effect = movimiento.efecto
            movimientos_reducidos.append(
                MovimientoReducido(
                    id=movimiento_id,
                    nombre=movimiento_name,
                    tipo=[],
                    categoria=movimiento_category,
                    potencia=movimiento_power,
                    precision=movimiento_accuracy,
                    usos=movimiento_pp,
                    efecto=movimiento_effect,
                )
            )
        return movimientos_reducidos
