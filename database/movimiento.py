from models.movimiento import (
    Movimiento,
    MovimientoReducido,
    PokemonMovimiento,
)
from models.tipo import Tipo
from models.tablas import Movimiento as MovimientoTabla
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status


class DBMovimientos:
    def buscar_movimiento(self, session: Session, id: int) -> Movimiento:
        query = select(MovimientoTabla).options(selectinload(MovimientoTabla.pokemons)).where(MovimientoTabla.id == id)  # type: ignore
        movimiento = session.exec(query).first()
        movimiento_huevo: list[PokemonMovimiento] = []
        movimiento_nivel: list[PokemonMovimiento] = []
        movimiento_maquina: list[PokemonMovimiento] = []
        if movimiento:
            for pokemon in movimiento.pokemons:
                if pokemon.method_id == 2:
                    movimiento_huevo.append(
                        PokemonMovimiento(
                            id=pokemon.pokemon.id,
                            imagen=pokemon.pokemon.imagen,
                            nombre=pokemon.pokemon.nombre,
                            altura=pokemon.pokemon.altura,
                            peso=pokemon.pokemon.peso,
                        )
                    )
                if pokemon.method_id == 4:
                    movimiento_maquina.append(
                        PokemonMovimiento(
                            id=pokemon.pokemon.id,
                            imagen=pokemon.pokemon.imagen,
                            nombre=pokemon.pokemon.nombre,
                            altura=pokemon.pokemon.altura,
                            peso=pokemon.pokemon.peso,
                        )
                    )
                if pokemon.method_id == 1:
                    movimiento_nivel.append(
                        PokemonMovimiento(
                            id=pokemon.pokemon.id,
                            imagen=pokemon.pokemon.imagen,
                            nombre=pokemon.pokemon.nombre,
                            altura=pokemon.pokemon.altura,
                            peso=pokemon.pokemon.peso,
                        )
                    )
            return Movimiento(
                id=movimiento.id,
                nombre=movimiento.nombre,
                tipo=Tipo(id=movimiento.tipo.id, nombre=movimiento.tipo.nombre),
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

    def lista_movimientos(self, session: Session) -> list[MovimientoReducido]:
        query = select(MovimientoTabla).options(selectinload(MovimientoTabla.tipo))  # type: ignore
        movimientos = session.exec(query).all()
        lista_movimientos: list[MovimientoReducido] = []
        for movimiento in movimientos:
            if movimiento.tipo is not None:
                lista_movimientos.append(
                    MovimientoReducido(
                        id=movimiento.id,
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
