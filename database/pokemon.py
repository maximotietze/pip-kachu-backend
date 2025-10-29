from models.pokemon import Pokemon, PokemonReducido, PokemonEvolucion
from models.tablas import Pokemon as PokemonTabla, PokemonTipo, Tipo as TipoTabla
from models.tipo import Tipo, TipoPokemon
from models.estadisticas import Estadistica
from models.movimiento import MovimientoReducido
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload

from fastapi import HTTPException, status


class DBPokemons:
    # Base de datos de pokemons
    def __init__(self) -> None:
        self.pokemons = []

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None:
        self.pokemons = pokemons

    # Funcion que busca un pokemon por id
    def buscar_pokemon(self, session: Session, id: int) -> Pokemon:
        query = (
            select(PokemonTabla)
            .where(PokemonTabla.pokemon_id == id)
            .options(
                selectinload(PokemonTabla.tipos).options(
                    selectinload(PokemonTipo.tipo_1).selectinload(
                        TipoTabla.debilidades
                    ),
                    selectinload(PokemonTipo.tipo_2).selectinload(
                        TipoTabla.debilidades
                    ),
                )
            )
            .options(selectinload(PokemonTabla.evoluciones))
            .options(selectinload(PokemonTabla.estadisticas))
            .options(selectinload(PokemonTabla.evoluciones))  # type: ignore
            .options(selectinload(PokemonTabla.movimientos))  # type: ignore
        )
        resultado = session.exec(query).first()
        resultado = session.exec(query).first()

        tipos_del_pokemon = []
        if resultado:
            for tipo in resultado.tipos:
                debilidades: list[Tipo] = []
                for debilidad in tipo.tipo_1.debilidades:
                    nueva_debilidad = Tipo(
                        id=debilidad.tipo_id, nombre=debilidad.nombre
                    )
                    debilidades.append(nueva_debilidad)

                tipos_del_pokemon.append(
                    TipoPokemon(
                        id=tipo.tipo_1.tipo_id,
                        nombre=tipo.tipo_1.nombre,
                        debilidad=debilidades,
                    )
                )
                if tipo.tipo_2:
                    debilidades: list[Tipo] = []
                    for debilidad in tipo.tipo_2.debilidades:
                        nueva_debilidad = Tipo(
                            id=debilidad.tipo_id, nombre=debilidad.nombre
                        )
                        debilidades.append(nueva_debilidad)
                    tipos_del_pokemon.append(
                        TipoPokemon(
                            id=tipo.tipo_2.tipo_id,
                            nombre=tipo.tipo_2.nombre,
                            debilidad=debilidades,
                        )
                    )
            evoluciones_pokemon = []
            for evolucion in resultado.evoluciones:
                evoluciones_pokemon.append(
                    PokemonEvolucion(
                        id=evolucion.pokemon_id,
                        imagen=evolucion.pokemon_imagen,
                        nombre=evolucion.pokemon_nombre,
                    )
                )
            pokemon_huevo = []
            pokemon_nivel = []
            pokemon_maquina = []
            for movimiento in resultado.movimientos:
                if movimiento.method_id == 2:
                    pokemon_huevo.append(
                        MovimientoReducido(
                            id=movimiento.movimiento.move_id,
                            nombre=movimiento.movimiento.nombre,
                            tipo=Tipo(
                                id=movimiento.movimiento.tipo.tipo_id,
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
                    pokemon_maquina.append(
                        MovimientoReducido(
                            id=movimiento.movimiento.move_id,
                            nombre=movimiento.movimiento.nombre,
                            tipo=Tipo(
                                id=movimiento.movimiento.tipo.tipo_id,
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
                    pokemon_nivel.append(
                        MovimientoReducido(
                            id=movimiento.movimiento.move_id,
                            nombre=movimiento.movimiento.nombre,
                            tipo=Tipo(
                                id=movimiento.movimiento.tipo.tipo_id,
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
                id=resultado.pokemon_id,
                nombre=resultado.pokemon_nombre,
                imagen=resultado.pokemon_imagen,
                altura=resultado.pokemon_altura,
                peso=resultado.pokemon_peso,
                tipos=tipos_del_pokemon,
                evoluciones=evoluciones_pokemon,
                estadisticas=Estadistica(
                    ataque=resultado.estadisticas.ataque,
                    defensa=resultado.estadisticas.defensa,
                    ataque_especial=resultado.estadisticas.ataque_especial,
                    defensa_especial=resultado.estadisticas.defensa_especial,
                    puntos_de_golpe=resultado.estadisticas.puntos_de_golpe,
                    velocidad=resultado.estadisticas.velocidad,
                ),
                movimientos_huevo=pokemon_huevo,
                movimientos_maquina=pokemon_maquina,
                movimientos_nivel=pokemon_nivel,
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon no encontrado"
        )

    def lista_pokemons_tabla(self, session: Session) -> list[PokemonReducido]:
        pokemons = session.exec(
            select(PokemonTabla).options(selectinload(PokemonTabla.tipos))  # type: ignore
        ).all()
        lista_pokemons = []
        for pokemon in pokemons:
            for tipo in pokemon.tipos:
                tipos_lista = []
                tipos_lista.append(
                    Tipo(id=tipo.tipo_1.tipo_id, nombre=tipo.tipo_1.nombre)
                )
                if tipo.tipo_2:
                    tipos_lista.append(
                        Tipo(id=tipo.tipo_2.tipo_id, nombre=tipo.tipo_2.nombre)
                    )
            lista_pokemons.append(
                PokemonReducido(
                    id=pokemon.pokemon_id,
                    nombre=pokemon.pokemon_nombre,
                    imagen=pokemon.pokemon_imagen,
                    tipos=tipos_lista,
                )
            )

        return lista_pokemons

    # Funcion que lista todos los pokemons en su version reducida
    def lista_pokemon_reducido(self) -> list[PokemonReducido]:
        # Lista vacia de todos los pokemons en su version reducida
        pokemons_reducidos: list[PokemonReducido] = []
        # Recorro todos los pokemons y los agrego a la lista de pokemons reducidos
        for pokemon in self.pokemons:
            id_pokemon = pokemon.id
            nombre_pokemon = pokemon.nombre
            imagen_pokemon = pokemon.imagen
            tipos_pokemon: list[Tipo] = []
            for tipo in pokemon.tipos:
                pokemon_tipo_id = tipo.id
                pokemon_tipo_nombre = tipo.nombre
                tipos_pokemon.append(
                    Tipo(id=pokemon_tipo_id, nombre=pokemon_tipo_nombre)
                )
            pokemons_reducidos.append(
                PokemonReducido(
                    id=id_pokemon,
                    nombre=nombre_pokemon,
                    imagen=imagen_pokemon,
                    tipos=tipos_pokemon,
                )
            )
        return pokemons_reducidos

    # Funcion que filtra los pokemons por tipo y/o nombre parcial
    def filtrar_pokemons(
        self, tipo: int | None = None, nombre_parcial: str | None = None
    ) -> list[PokemonReducido]:
        # Si no se pasa ningun filtro, devuelve todos los pokemons
        lista_pokemon = self.lista_pokemon_reducido()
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
