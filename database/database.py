from models.pokemon import Pokemon
from models.estadisticas import Estadistica


class Database:
    def __init__(self):
        self.pokemons = []

    def cargar_pokemons(self, pokemons: list[Pokemon]):
        self.pokemons = pokemons

    def lista(self) -> list[Pokemon]:
        return self.pokemons
