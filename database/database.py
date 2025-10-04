from models.pokemon import Pokemon, PokemonReducido
from models.movimiento import Movimiento, MovimientoReducido
from models.equipo import Equipo, EquipoReducido
from models.error import Error


class DBPokemons:
    def __init__(self) -> None:
        self.pokemons = []

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None:
        self.pokemons = pokemons

    def buscar_pokemon(self, id) -> Pokemon | Error:
        for pokemon in self.pokemons:
            if id == pokemon.id:
                return pokemon
        return Error(detalle="Pokemon no encontrado")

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


class DBMovimientos:
    def __init__(self) -> None:
        self.movimientos = []

    def cargar_movimientos(self, movimientos: list[Movimiento]) -> None:
        self.movimientos = movimientos

    def buscar_movimiento(self, id) -> Movimiento | Error:
        for movimiento in self.movimientos:
            if id == movimiento.id:
                return movimiento
        return Error(detalle="Movimiento no encontrado")

    def lista_movimientos_reducido(self) -> list[MovimientoReducido]:
        movimientos_reducidos = []
        for movimiento in self.movimientos:
            movimiento_id = movimiento.id
            movimiento_name = movimiento.nombre
            movimiento_category = movimiento.categoria
            movimiento_power = movimiento.potencia
            movimiento_accuracy = movimiento.precision
            movimiento_pp = movimiento.usos
            movimiento_effect = movimiento.efecto
            movimientos_reducidos.append(
                MovimientoReducido(
                    id=movimiento_id,
                    nombre=movimiento_name,
                    tipo=[],
                    categoria=movimiento_category,
                    potencia=movimiento_power,
                    precision=movimiento_accuracy,
                    usos=movimiento_pp,
                    efecto=movimiento_effect,
                )
            )
        return movimientos_reducidos


class DBEquipos:
    # no tiene uso ahora y esta mal, ignorar
    def __init__(self):
        self.equipos = []

    def agregar_equipo(self, nombre_equipo) -> Equipo | Error:
        for equipo in self.equipos:
            if equipo.nombre == nombre_equipo:
                return Error(detalle=f"El equipo {nombre_equipo} ya existe")
        id_equipo = len(self.equipos) + 1
        return Equipo(id=id_equipo, nombre=nombre_equipo, integrantes=[])

    def cargar_equipos(self, equipos: list[EquipoReducido]) -> None:
        self.equipos = equipos

    def lista_equipos(self) -> list[EquipoReducido]:
        return self.equipos
