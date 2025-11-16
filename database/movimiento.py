from models.movimiento import (
    Movimiento,
    MovimientoReducido,
    PokemonMovimiento,
    FiltroMovimiento,
)
from models.tipo import Tipo
from models.tablas import Movimiento as MovimientoTabla

from sqlmodel import Session, select
from sqlalchemy.orm import selectinload

from fastapi import HTTPException, status

# Constantes para los métodos de aprendizaje de movimientos
METHOD_ID_NIVEL = 1
METHOD_ID_HUEVO = 2
METHOD_ID_MAQUINA = 4


class DBMovimientos:
    # Funciones auxiliares para reutilizar código

    def construir_pokemon_movimiento(self, pokemon) -> PokemonMovimiento:
        # Construye un PokemonMovimiento a partir de un pokemon de la relación
        return PokemonMovimiento(
            id=pokemon.pokemon.id,
            imagen=pokemon.pokemon.imagen,
            nombre=pokemon.pokemon.nombre,
            altura=pokemon.pokemon.altura,
            peso=pokemon.pokemon.peso,
        )

    def construir_movimiento_reducido(
        self, movimiento_tabla: MovimientoTabla
    ) -> MovimientoReducido:
        # Construye un MovimientoReducido a partir de un MovimientoTabla
        return MovimientoReducido(
            id=movimiento_tabla.id,
            nombre=movimiento_tabla.nombre,
            tipo=Tipo(id=movimiento_tabla.tipo.id, nombre=movimiento_tabla.tipo.nombre),
            categoria=movimiento_tabla.categoria,
            potencia=movimiento_tabla.potencia,
            precision=movimiento_tabla.precision,
            usos=movimiento_tabla.usos,
            efecto=movimiento_tabla.efecto,
        )

    # Funcion para buscar un movimiento por id
    def buscar_movimiento(self, session: Session, id: int) -> Movimiento:
        query = select(MovimientoTabla).options(selectinload(MovimientoTabla.pokemons)).where(MovimientoTabla.id == id)  # type: ignore
        movimiento = session.exec(query).first()

        if movimiento is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento no encontrado"
            )

        movimiento_huevo: list[PokemonMovimiento] = []
        movimiento_nivel: list[PokemonMovimiento] = []
        movimiento_maquina: list[PokemonMovimiento] = []

        for pokemon in movimiento.pokemons:
            pokemon_mov = self.construir_pokemon_movimiento(pokemon)

            if pokemon.method_id == METHOD_ID_HUEVO:
                movimiento_huevo.append(pokemon_mov)
            elif pokemon.method_id == METHOD_ID_MAQUINA:
                movimiento_maquina.append(pokemon_mov)
            elif pokemon.method_id == METHOD_ID_NIVEL:
                movimiento_nivel.append(pokemon_mov)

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

    def lista_movimientos(
        self, session: Session, filtros: FiltroMovimiento
    ) -> list[MovimientoReducido]:
        query = select(MovimientoTabla).options(selectinload(MovimientoTabla.tipo)).limit(filtros.limit).offset(filtros.offset)  # type: ignore
        movimientos = session.exec(query).all()
        lista_movimientos: list[MovimientoReducido] = []
        for movimiento in movimientos:
            if movimiento.tipo is not None:
                lista_movimientos.append(self.construir_movimiento_reducido(movimiento))
        return lista_movimientos

    def filtrar_movimientos(
        self, session: Session, filtros: FiltroMovimiento
    ) -> list[MovimientoReducido]:
        query = self.__build_list_query(filtros)
        movimientos = session.exec(query).all()

        if not movimientos:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontraron movimientos",
            )

        lista_movimientos: list[MovimientoReducido] = []
        for movimiento in movimientos:
            if movimiento.tipo:
                lista_movimientos.append(self.construir_movimiento_reducido(movimiento))
        return lista_movimientos

    def __build_list_query(self, filtros: FiltroMovimiento):
        query = select(MovimientoTabla).options(selectinload(MovimientoTabla.tipo))  # type: ignore

        # Filtro por nombre parcial
        if filtros.nombre_parcial is not None:
            query = query.where(MovimientoTabla.nombre.like(f"%{filtros.nombre_parcial}%"))  # type: ignore

        # Filtro por tipo
        if filtros.tipo is not None:
            query = query.where(MovimientoTabla.tipo_id == filtros.tipo)

        query = query.limit(filtros.limit).offset(filtros.offset)
        return query
