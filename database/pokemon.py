from models.pokemon import Pokemon, PokemonReducido, PokemonIntegrante
from models.tablas import (
    Pokemon as PokemonTabla,
    PokemonTipo as PokemonTipoTabla,
    Tipo as TipoTabla,
    Estadistica as EstadisticaTabla,
)
from models.estadisticas import Estadistica
from models.tipo import Tipo
from sqlmodel import Session, select
from sqlalchemy.orm import aliased

from fastapi import HTTPException, status


class DBPokemons:
    # Base de datos de pokemons
    def __init__(self) -> None:
        self.pokemons = []

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None:
        self.pokemons = pokemons

    # Funcion que busca un pokemon por id
    def buscar_pokemon(self, id) -> Pokemon:
        for pokemon in self.pokemons:
            if id == pokemon.id:
                return pokemon
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon no encontrado"
        )

    def lista_pokemons_tabla(self, session: Session):
        t1 = aliased(TipoTabla)
        t2 = aliased(TipoTabla)
        e = aliased(EstadisticaTabla)
        query = (
            select(
                PokemonTabla.pokemon_id,
                PokemonTabla.pokemon_nombre,
                PokemonTabla.pokemon_imagen,
                PokemonTipoTabla.tipo_id_1,
                t1.nombre.label("tipo1_nombre"),
                PokemonTipoTabla.tipo_id_2,
                t2.nombre.label("tipo2_nombre"),
                e.ataque,
                e.defensa,
                e.ataque_especial,
                e.defensa_especial,
                e.puntos_de_golpe,
                e.velocidad,
            )
            .join(
                PokemonTipoTabla, PokemonTipoTabla.pokemon_id == PokemonTabla.pokemon_id
            )
            .join(t1, PokemonTipoTabla.tipo_id_1 == t1.tipo_id)
            .join(e, e.pokemon_id == PokemonTabla.pokemon_id)
            .outerjoin(t2, PokemonTipoTabla.tipo_id_2 == t2.tipo_id)
        )
        pokemons = session.exec(query).mappings().all()
        lista_pokemons = []
        for pokemon in pokemons:
            if pokemon["tipo_id_2"] is None:
                tipo = [Tipo(id=pokemon["tipo_id_1"], nombre=pokemon["tipo1_nombre"])]
            else:
                tipo = [
                    Tipo(id=pokemon["tipo_id_1"], nombre=pokemon["tipo1_nombre"]),
                    Tipo(id=pokemon["tipo_id_2"], nombre=pokemon["tipo2_nombre"]),
                ]
            estadistica = Estadistica(
                ataque=pokemon["ataque"],
                defensa=pokemon["defensa"],
                ataque_especial=pokemon["ataque_especial"],
                defensa_especial=pokemon["defensa_especial"],
                puntos_de_golpe=pokemon["puntos_de_golpe"],
                velocidad=pokemon["velocidad"],
            )
            lista_pokemons.append(
                PokemonIntegrante(
                    id=pokemon["pokemon_id"],
                    nombre=pokemon["pokemon_nombre"],
                    imagen=pokemon["pokemon_imagen"],
                    tipos=tipo,
                    estadisticas=estadistica,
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
