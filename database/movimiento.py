from models.movimiento import Movimiento, MovimientoReducido
from models.tipo import Tipo as Tipos
from models.tablas import Movimiento as MovimientoTabla
from sqlmodel import Session, select
from sqlalchemy.orm import joinedload, selectinload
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

    def lista_movimientos_tabla(self, session: Session) -> list[MovimientoReducido]:
        movimientos = session.exec(
            select(MovimientoTabla).options(selectinload(MovimientoTabla.tipo))
        ).all()
        lista_movimientos = []
        for movimiento in movimientos:
            if movimiento.tipo is not None:
                lista_movimientos.append(
                    MovimientoReducido(
                        id=movimiento.move_id,
                        nombre=movimiento.nombre,
                        tipo=Tipos(
                            id=movimiento.tipo_id, nombre=movimiento.tipo.nombre
                        ),
                        categoria=movimiento.categoria,
                        potencia=movimiento.potencia,
                        precision=movimiento.precision,
                        usos=movimiento.usos,
                        efecto=movimiento.efecto,
                    )
                )
        return lista_movimientos
