from models.movimiento import (
    Movimiento,
    MovimientoReducido,
    PokemonMovimiento,
)
from models.tipo import Tipo
from models.tablas import Movimiento as MovimientoTabla
from sqlmodel import Session, select
from sqlalchemy.orm import joinedload, selectinload
from fastapi import HTTPException, status


class DBMovimientos:
    def buscar_movimiento_tabla(self, session: Session, id: int) -> Movimiento:
        movimiento = session.exec(
            select(MovimientoTabla)
            .options(selectinload(MovimientoTabla.pokemons))  # type: ignore
            .where(MovimientoTabla.move_id == id)
        ).first()
        movimiento_huevo = []
        movimiento_nivel = []
        movimiento_maquina = []
        if movimiento:
            for pokemon in movimiento.pokemons:
                if pokemon.method_id == 2:
                    movimiento_huevo.append(
                        PokemonMovimiento(
                            id=pokemon.pokemon.pokemon_id,
                            imagen=pokemon.pokemon.pokemon_imagen,
                            nombre=pokemon.pokemon.pokemon_nombre,
                            altura=pokemon.pokemon.pokemon_altura,
                            peso=pokemon.pokemon.pokemon_peso,
                        )
                    )
                if pokemon.method_id == 4:
                    movimiento_maquina.append(
                        PokemonMovimiento(
                            id=pokemon.pokemon.pokemon_id,
                            imagen=pokemon.pokemon.pokemon_imagen,
                            nombre=pokemon.pokemon.pokemon_nombre,
                            altura=pokemon.pokemon.pokemon_altura,
                            peso=pokemon.pokemon.pokemon_peso,
                        )
                    )
                if pokemon.method_id == 1:
                    movimiento_nivel.append(
                        PokemonMovimiento(
                            id=pokemon.pokemon.pokemon_id,
                            imagen=pokemon.pokemon.pokemon_imagen,
                            nombre=pokemon.pokemon.pokemon_nombre,
                            altura=pokemon.pokemon.pokemon_altura,
                            peso=pokemon.pokemon.pokemon_peso,
                        )
                    )
            return Movimiento(
                id=movimiento.move_id,
                nombre=movimiento.nombre,
                tipo=Tipo(id=movimiento.tipo.tipo_id, nombre=movimiento.tipo.nombre),
                categoria=movimiento.categoria,
                potencia=movimiento.potencia,
                precision=movimiento.precision,
                usos=movimiento.usos,
                efecto=movimiento.efecto,
                pokemon_por_huevo=movimiento_huevo,
                pokemon_por_nivel=movimiento_nivel,
                pokemon_por_maquina=movimiento_maquina,
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento no encontrado"
        )

    def lista_movimientos_tabla(self, session: Session) -> list[MovimientoReducido]:
        movimientos = session.exec(
            select(MovimientoTabla).options(selectinload(MovimientoTabla.tipo))  # type: ignore
        ).all()
        lista_movimientos = []
        for movimiento in movimientos:
            if movimiento.tipo is not None:
                lista_movimientos.append(
                    MovimientoReducido(
                        id=movimiento.move_id,
                        nombre=movimiento.nombre,
                        tipo=Tipo(id=movimiento.tipo_id, nombre=movimiento.tipo.nombre),
                        categoria=movimiento.categoria,
                        potencia=movimiento.potencia,
                        precision=movimiento.precision,
                        usos=movimiento.usos,
                        efecto=movimiento.efecto,
                    )
                )
        return lista_movimientos
