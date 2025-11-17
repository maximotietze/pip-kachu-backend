from models.pokemon import Pokemon, PokemonReducido, PokemonEvolucion, FiltroPokemon
from models.tablas import (
    Pokemon as PokemonTabla,
    PokemonTipo,
    Estadistica as EstadisticaTabla,
)
from models.tipo import Tipo, TipoPokemon
from models.estadisticas import Estadistica
from models.movimiento import MovimientoReducido

from sqlmodel import Session, select
from sqlalchemy.orm import selectinload

from fastapi import HTTPException, status

# Constantes para los IDs de métodos de aprendizaje
METHOD_ID_NIVEL = 1
METHOD_ID_HUEVO = 2
METHOD_ID_MAQUINA = 4


class DBPokemons:
    # Funciones auxiliares para reutilizar código

    def construir_tipo(self, tipo) -> Tipo:
        # Construye un objeto Tipo a partir de un tipo de la BD
        return Tipo(id=tipo.id, nombre=tipo.nombre)

    def construir_lista_debilidades(self, tipo) -> list[Tipo]:
        # Construye la lista de debilidades para un tipo
        debilidades: list[Tipo] = []
        for debilidad in tipo.debilidades:
            debilidades.append(self.construir_tipo(debilidad))
        return debilidades

    def construir_tipo_pokemon(self, tipo_rel) -> list[TipoPokemon]:
        # Construye la lista de TipoPokemon a partir de una relación PokemonTipo
        tipos_pokemon: list[TipoPokemon] = []

        # Agregar tipo 1
        debilidades_tipo1 = self.construir_lista_debilidades(tipo_rel.tipo_1)
        tipos_pokemon.append(
            TipoPokemon(
                id=tipo_rel.tipo_1.id,
                nombre=tipo_rel.tipo_1.nombre,
                debilidad=debilidades_tipo1,
            )
        )

        # Agregar tipo 2 si existe
        if tipo_rel.tipo_2:
            debilidades_tipo2 = self.construir_lista_debilidades(tipo_rel.tipo_2)
            tipos_pokemon.append(
                TipoPokemon(
                    id=tipo_rel.tipo_2.id,
                    nombre=tipo_rel.tipo_2.nombre,
                    debilidad=debilidades_tipo2,
                )
            )

        return tipos_pokemon

    def construir_movimiento_reducido(self, movimiento) -> MovimientoReducido:
        # Construye un objeto MovimientoReducido a partir de un movimiento de la BD
        return MovimientoReducido(
            id=movimiento.movimiento.id,
            nombre=movimiento.movimiento.nombre,
            tipo=Tipo(
                id=movimiento.movimiento.tipo.id,
                nombre=movimiento.movimiento.tipo.nombre,
            ),
            categoria=movimiento.movimiento.categoria,
            potencia=movimiento.movimiento.potencia,
            precision=movimiento.movimiento.precision,
            usos=movimiento.movimiento.usos,
            efecto=movimiento.movimiento.efecto,
        )

    def construir_listas_movimientos(
        self, movimientos
    ) -> tuple[
        list[MovimientoReducido], list[MovimientoReducido], list[MovimientoReducido]
    ]:
        # Construye las tres listas de movimientos (huevo, maquina, nivel) a partir de los movimientos de un pokemon
        lista_movimientos_huevo: list[MovimientoReducido] = []
        lista_movimientos_nivel: list[MovimientoReducido] = []
        lista_movimientos_maquina: list[MovimientoReducido] = []

        for movimiento in movimientos:
            movimiento_reducido = self.construir_movimiento_reducido(movimiento)

            if movimiento.method_id == METHOD_ID_HUEVO:
                lista_movimientos_huevo.append(movimiento_reducido)
            elif movimiento.method_id == METHOD_ID_MAQUINA:
                lista_movimientos_maquina.append(movimiento_reducido)
            elif movimiento.method_id == METHOD_ID_NIVEL:
                lista_movimientos_nivel.append(movimiento_reducido)

        return (
            lista_movimientos_huevo,
            lista_movimientos_maquina,
            lista_movimientos_nivel,
        )

    def construir_pokemon_reducido(self, pokemon) -> PokemonReducido:
        # Construye un objeto PokemonReducido a partir de un pokemon de la BD
        tipos_lista: list[Tipo] = []
        for tipo_rel in pokemon.tipos:
            tipos_lista.append(self.construir_tipo(tipo_rel.tipo_1))
            if tipo_rel.tipo_2:
                tipos_lista.append(self.construir_tipo(tipo_rel.tipo_2))

        return PokemonReducido(
            id=pokemon.id,
            nombre=pokemon.nombre,
            imagen=pokemon.imagen,
            tipos=tipos_lista,
        )

    # Funcion que busca un pokemon por id
    def buscar_pokemon(self, session: Session, id: int) -> Pokemon:
        query = (
            select(PokemonTabla)
            .where(PokemonTabla.id == id)
            .options(selectinload(PokemonTabla.tipos))  # type: ignore
            .options(selectinload(PokemonTabla.evoluciones))  # type: ignore
            .options(selectinload(PokemonTabla.estadisticas))  # type: ignore
            .options(selectinload(PokemonTabla.evoluciones))  # type: ignore
            .options(selectinload(PokemonTabla.movimientos))  # type: ignore
        )
        # Pokemon con sus relaciones cargadas para retornarlo
        pokemon = session.exec(query).first()

        # Early return si no existe
        if not pokemon:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon no encontrado"
            )

        # Construir tipos con debilidades
        tipos_pokemon: list[TipoPokemon] = []
        for tipo in pokemon.tipos:
            tipos_pokemon.extend(self.construir_tipo_pokemon(tipo))

        # Construir evoluciones
        evoluciones_pokemon: list[PokemonEvolucion] = []
        for evolucion in pokemon.evoluciones:
            evoluciones_pokemon.append(
                PokemonEvolucion(
                    id=evolucion.id,
                    imagen=evolucion.imagen,
                    nombre=evolucion.nombre,
                )
            )

        # Construir listas de movimientos usando función auxiliar
        lista_movimientos_huevo, lista_movimientos_maquina, lista_movimientos_nivel = (
            self.construir_listas_movimientos(pokemon.movimientos)
        )

        return Pokemon(
            id=pokemon.id,
            nombre=pokemon.nombre,
            imagen=pokemon.imagen,
            altura=pokemon.altura,
            peso=pokemon.peso,
            tipos=tipos_pokemon,
            evoluciones=evoluciones_pokemon,
            estadisticas=Estadistica(
                ataque=pokemon.estadisticas.ataque,
                defensa=pokemon.estadisticas.defensa,
                ataque_especial=pokemon.estadisticas.ataque_especial,
                defensa_especial=pokemon.estadisticas.defensa_especial,
                puntos_de_golpe=pokemon.estadisticas.puntos_de_golpe,
                velocidad=pokemon.estadisticas.velocidad,
            ),
            movimientos_huevo=lista_movimientos_huevo,
            movimientos_maquina=lista_movimientos_maquina,
            movimientos_nivel=lista_movimientos_nivel,
        )

    # Funcion que lista los pokemons con paginacion
    def lista_pokemons(
        self, session: Session, filtros: FiltroPokemon
    ) -> list[PokemonReducido]:
        query = select(PokemonTabla).options(selectinload(PokemonTabla.tipos)).limit(filtros.limit).offset(filtros.offset)  # type: ignore
        pokemons = session.exec(query).all()

        lista_pokemons: list[PokemonReducido] = []
        for pokemon in pokemons:
            lista_pokemons.append(self.construir_pokemon_reducido(pokemon))

        return lista_pokemons

    # Funcion que filtra los pokemons por nombre, tipo y/o estadistica total minima
    def filtrar_pokemons(
        self, session: Session, filtros: FiltroPokemon
    ) -> list[PokemonReducido]:
        query = self.__build_list_query(filtros)
        pokemons = session.exec(query).all()

        if not pokemons:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontraron Pokémon",
            )

        lista_pokemons: list[PokemonReducido] = []
        for pokemon in pokemons:
            lista_pokemons.append(self.construir_pokemon_reducido(pokemon))

        return lista_pokemons

    def __build_list_query(self, filtros: FiltroPokemon):
        query = select(PokemonTabla).options(selectinload(PokemonTabla.tipos))  # type: ignore

        if filtros.nombre_parcial:
            query = query.where(PokemonTabla.nombre.like(f"%{filtros.nombre_parcial}%"))  # type: ignore

        if filtros.tipo:
            query = query.join(PokemonTipo).where(
                (PokemonTipo.tipo_id_1 == filtros.tipo)
                | (PokemonTipo.tipo_id_2 == filtros.tipo)
            )

        if filtros.min_stat:
            total_stats = (
                EstadisticaTabla.ataque
                + EstadisticaTabla.defensa
                + EstadisticaTabla.ataque_especial
                + EstadisticaTabla.defensa_especial
                + EstadisticaTabla.puntos_de_golpe
                + EstadisticaTabla.velocidad
            )
            query = query.join(
                EstadisticaTabla, EstadisticaTabla.pokemon_id == PokemonTabla.id  # type: ignore
            ).where(total_stats >= filtros.min_stat)

        query = query.limit(filtros.limit).offset(filtros.offset)
        return query
