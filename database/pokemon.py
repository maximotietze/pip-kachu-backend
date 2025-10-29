from models.pokemon import Pokemon, PokemonReducido, PokemonEvolucion
from models.tablas import Pokemon as PokemonTabla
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

        pokemon = session.exec(query).first()

        tipos_pokemon: list[TipoPokemon] = []
        if pokemon:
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

    def lista_pokemons(self, session: Session) -> list[PokemonReducido]:
        query = select(PokemonTabla).options(selectinload(PokemonTabla.tipos))  # type: ignore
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

    # Funcion que filtra los pokemons por tipo y/o nombre parcial
    def filtrar_pokemons(
        self, tipo: int | None = None, nombre_parcial: str | None = None
    ) -> list[PokemonReducido]:
        # Si no se pasa ningun filtro, devuelve todos los pokemons
        lista_pokemon = self.lista_pokemon_reducido()  # type: ignore
        # Filtro por tipo
        if tipo is not None:
            filtrados = []
            for pokemon in lista_pokemon:
                for pokemon_tipo in pokemon.tipos:
                    if tipo == pokemon_tipo.id:
                        filtrados.append(pokemon)
            lista_pokemon = filtrados
        # Filtro por nombre parcial
        if nombre_parcial is not None:
            filtrados = []
            for pokemon in lista_pokemon:
                if nombre_parcial.lower() in pokemon.nombre.lower():
                    filtrados.append(pokemon)
            lista_pokemon = filtrados

        return lista_pokemon
