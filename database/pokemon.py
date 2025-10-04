from models.pokemon import Pokemon, PokemonReducido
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
        pokemons_reducidos = []
        for pokemon in self.pokemons:
            pokemon_id = pokemon.id
            pokemon_name = pokemon.nombre
            pokemon_image = pokemon.imagen
            pokemons_reducidos.append(
                PokemonReducido(
                    id=pokemon_id, nombre=pokemon_name, imagen=pokemon_image, tipos=[]
                )
            )
        return pokemons_reducidos
