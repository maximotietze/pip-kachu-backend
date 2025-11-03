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


class DBPokemons:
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

        if pokemon:
            tipos_pokemon: list[TipoPokemon] = []
            for tipo in pokemon.tipos:
                debilidades: list[Tipo] = []
                for debilidad in tipo.tipo_1.debilidades:
                    nueva_debilidad = Tipo(id=debilidad.id, nombre=debilidad.nombre)
                    debilidades.append(nueva_debilidad)

                tipos_pokemon.append(
                    TipoPokemon(
                        id=tipo.tipo_1.id,
                        nombre=tipo.tipo_1.nombre,
                        debilidad=debilidades,
                    )
                )
                if tipo.tipo_2:
                    debilidades: list[Tipo] = []
                    for debilidad in tipo.tipo_2.debilidades:
                        nueva_debilidad = Tipo(id=debilidad.id, nombre=debilidad.nombre)
                        debilidades.append(nueva_debilidad)
                    tipos_pokemon.append(
                        TipoPokemon(
                            id=tipo.tipo_2.id,
                            nombre=tipo.tipo_2.nombre,
                            debilidad=debilidades,
                        )
                    )
            evoluciones_pokemon: list[PokemonEvolucion] = []
            for evolucion in pokemon.evoluciones:
                evoluciones_pokemon.append(
                    PokemonEvolucion(
                        id=evolucion.id,
                        imagen=evolucion.imagen,
                        nombre=evolucion.nombre,
                    )
                )
            lista_movimientos_huevo: list[MovimientoReducido] = []
            lista_movimientos_nivel: list[MovimientoReducido] = []
            lista_movimientos_maquina: list[MovimientoReducido] = []
            for movimiento in pokemon.movimientos:
                if movimiento.method_id == 2:
                    lista_movimientos_huevo.append(
                        MovimientoReducido(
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
                    )
                if movimiento.method_id == 4:
                    lista_movimientos_maquina.append(
                        MovimientoReducido(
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
                    )
                if movimiento.method_id == 1:
                    lista_movimientos_nivel.append(
                        MovimientoReducido(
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
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon no encontrado"
        )

    # Funcion que lista los pokemons con paginacion
    def lista_pokemons(
        self, session: Session, filtros: FiltroPokemon
    ) -> list[PokemonReducido]:
        query = select(PokemonTabla).options(selectinload(PokemonTabla.tipos)).limit(filtros.limit).offset(filtros.offset)  # type: ignore
        pokemons = session.exec(query).all()
        lista_pokemons: list[PokemonReducido] = []
        for pokemon in pokemons:
            for tipo in pokemon.tipos:
                tipos_lista: list[Tipo] = []
                tipos_lista.append(Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre))
                if tipo.tipo_2:
                    tipos_lista.append(
                        Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre)
                    )
            lista_pokemons.append(
                PokemonReducido(
                    id=pokemon.id,
                    nombre=pokemon.nombre,
                    imagen=pokemon.imagen,
                    tipos=tipos_lista,
                )
            )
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
            tipos_lista: list[Tipo] = []
            for tipo_rel in pokemon.tipos:
                tipos_lista.append(
                    Tipo(id=tipo_rel.tipo_1.id, nombre=tipo_rel.tipo_1.nombre)
                )
                if tipo_rel.tipo_2:
                    tipos_lista.append(
                        Tipo(id=tipo_rel.tipo_2.id, nombre=tipo_rel.tipo_2.nombre)
                    )

            lista_pokemons.append(
                PokemonReducido(
                    id=pokemon.id,
                    nombre=pokemon.nombre,
                    imagen=pokemon.imagen,
                    tipos=tipos_lista,
                )
            )

        return lista_pokemons

    def __build_list_query(self, filtros: FiltroPokemon):
        query = select(PokemonTabla).options(selectinload(PokemonTabla.tipos))  # type: ignore

        if filtros:
            data = filtros.model_dump(exclude={"limit", "offset"}, exclude_none=True)

            if "nombre_parcial" in data:
                nombre = data["nombre_parcial"]
                query = query.where(PokemonTabla.nombre.like(f"%{nombre}%"))  # type: ignore

            if "tipo" in data:
                tipo_id = data["tipo"]
                query = query.join(PokemonTipo).where(
                    (PokemonTipo.tipo_id_1 == tipo_id)
                    | (PokemonTipo.tipo_id_2 == tipo_id)
                )

            if "min_stat" in data:
                minimo = data["min_stat"]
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
                ).where(total_stats >= minimo)

        query = query.limit(filtros.limit).offset(filtros.offset)
        return query
