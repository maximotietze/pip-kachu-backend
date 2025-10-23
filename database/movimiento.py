from models.movimiento import Movimiento, MovimientoReducido
from fastapi import HTTPException, status


class DBMovimientos:
    # Base de datos de movimientos
    def __init__(self) -> None:
        self.movimientos = []

    def cargar_movimientos(self, movimientos: list[Movimiento]) -> None:
        self.movimientos = movimientos

    # Funcion que busca un movimiento por id
    def buscar_movimiento(self, id) -> Movimiento:
        for movimiento in self.movimientos:
            if id == movimiento.id:
                return movimiento
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento no encontrado"
        )

    # Funcion que lista todos los movimientos en su version reducida
    def lista_movimientos_reducido(self) -> list[MovimientoReducido]:
        # Lista vacia de todos los movimientos en su version reducida
        movimientos_reducidos = []
        # Recorro todos los movimientos y los agrego a la lista de movimientos reducidos
        for movimiento in self.movimientos:
            id_movimiento = movimiento.id
            nombre_movimiento = movimiento.nombre
            tipo_movimiento = movimiento.tipo
            categoria_movimiento = movimiento.categoria
            potencia_movimiento = movimiento.potencia
            precision_movimiento = movimiento.precision
            pp_movimiento = movimiento.usos
            efecto_movimiento = movimiento.efecto
            movimientos_reducidos.append(
                MovimientoReducido(
                    id=id_movimiento,
                    nombre=nombre_movimiento,
                    tipo=tipo_movimiento,
                    categoria=categoria_movimiento,
                    potencia=potencia_movimiento,
                    precision=precision_movimiento,
                    usos=pp_movimiento,
                    efecto=efecto_movimiento,
                )
            )
        return movimientos_reducidos
