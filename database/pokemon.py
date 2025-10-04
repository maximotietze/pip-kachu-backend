from models.pokemon import Pokemon, PokemonReducido
from models.error import Error
from fastapi import HTTPException, status


class DBPokemons:
    def __init__(self) -> None:  #no va 
        self.pokemons = []

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None: #no va 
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
    
    def filtrar_pokemons(
        self, tipo: int | None = None, nombre_parcial: str | None = None
    ) -> list[PokemonReducido]:

        lista_pokemon = self.lista_pokemon_reducido()

        if tipo is not None:
            filtrados = []
            for pokemon in lista_pokemon:
                if tipo in pokemon.tipos:
                    filtrados.append(pokemon)
            lista_pokemon = filtrados

        if nombre_parcial is not None:
            filtrados = []
            for pokemon in lista_pokemon:
                if nombre_parcial.lower() in pokemon.nombre.lower():
                    filtrados.append(pokemon)
            lista_pokemon = filtrados
        
        if not lista_pokemon:
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pokemons no encontrados")

        return lista_pokemon
    

