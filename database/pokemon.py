from models.pokemon import Pokemon, PokemonReducido
from models.tipo import Tipo
from models.error import Error

from fastapi import HTTPException, status


class DBPokemons:
    def __init__(self) -> None:
        self.pokemons = []

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None:
        self.pokemons = pokemons

    def buscar_pokemon(self, id) -> Pokemon:
        for pokemon in self.pokemons:
            if id == pokemon.id:
                return pokemon
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon no encontrado"
        )

    def lista_pokemon_reducido(self) -> list[PokemonReducido]:
        pokemons_reducidos: list[PokemonReducido] = []
        for pokemon in self.pokemons:
            pokemon_id = pokemon.id
            pokemon_name = pokemon.nombre
            pokemon_image = pokemon.imagen
            pokemon_types: list[Tipo] = []
            for tipo in pokemon.tipos:
                pokemon_type_id = tipo.id
                pokemon_type_name = tipo.nombre
                pokemon_types.append(Tipo(id=pokemon_type_id, nombre=pokemon_type_name))
            pokemons_reducidos.append(
                PokemonReducido(
                    id=pokemon_id,
                    nombre=pokemon_name,
                    imagen=pokemon_image,
                    tipos=pokemon_types,
                )
            )
        return pokemons_reducidos

    def filtrar_pokemons(
        self, tipo: int | None = None, nombre_parcial: str | None = None
    ) -> list[PokemonReducido]:

        lista_pokemon = self.lista_pokemon_reducido()

        if tipo is not None:
            filtrados = []
            for pokemon in lista_pokemon:
                for pokemon_tipo in pokemon.tipos:
                    if tipo == pokemon_tipo.id:
                        filtrados.append(pokemon)
            lista_pokemon = filtrados

        if nombre_parcial is not None:
            filtrados = []
            for pokemon in lista_pokemon:
                if nombre_parcial.lower() in pokemon.nombre.lower():
                    filtrados.append(pokemon)
            lista_pokemon = filtrados

        return lista_pokemon
