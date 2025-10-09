from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.error import Error
from models.integrante import AgregarIntegrante, Integrante
from models.pokemon import PokemonReducido
from models.tipo import Tipo
from fastapi import HTTPException, status
from itertools import count
import csv

_id_counter = count(1)


def nombre_por_pokemon_id(id_pokemon, pokemon_path) -> str:
    with open(pokemon_path, encoding="utf-8") as f:
        all_pokemons = csv.DictReader(f, delimiter=",")
        for pokemon in all_pokemons:
            if int(pokemon["id"]) == id_pokemon:
                return pokemon["identifier"]


def tomar_todos_tipos_id_pokemon(
    id_pokemon, type_names_path, pokemon_types_path
) -> list[Tipo]:
    types_id: list[int] = []
    all_tipos: list[Tipo] = []
    with open(pokemon_types_path, encoding="utf-8") as f:
        all_pokemon_types = csv.DictReader(f, delimiter=",")
        for pokemon_type in all_pokemon_types:
            if int(pokemon_type["pokemon_id"]) == id_pokemon:
                types_id.append(int(pokemon_type["type_id"]))

    with open(type_names_path, encoding="utf-8") as f2:
        all_type_names = csv.DictReader(f2, delimiter=",")
        for type_name in all_type_names:
            if (
                int(type_name["type_id"]) in types_id
                and int(type_name["local_language_id"]) == 7
            ):
                nuevo_tipo = Tipo(
                    id=int(type_name["type_id"]), nombre=type_name["name"]
                )
                all_tipos.append(nuevo_tipo)
    return all_tipos


class DBEquipos:
    def __init__(self):
        self.equipos = []

    def cargar_equipos(self, equipos: list[Equipo]) -> None:
        self.equipos = equipos

    def crear_equipo(self, crear_equipo: CrearEquipo) -> Equipo:
        # revisa si ya existe un equipo con el mismo nombre
        for equipo in self.equipos:
            if equipo.nombre == crear_equipo.nombre:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo {crear_equipo} ya existe",
                )
        # crear un nuevo equipo con ID autoincremental
        nuevo_equipo = Equipo(nombre=crear_equipo.nombre)
        self.equipos.append(nuevo_equipo)
        return nuevo_equipo

    def lista_equipos(self) -> list[EquipoReducido]:
        equipos_reducidos = []
        for equipo in self.equipos:
            id_equipo = equipo.id
            nombre_equipo = equipo.nombre
            cantidad_integrantes_equipo = len(equipo.integrantes)
            equipos_reducidos.append(
                EquipoReducido(
                    id=id_equipo,
                    nombre=nombre_equipo,
                    cantidad_integrantes=cantidad_integrantes_equipo,
                )
            )
        return equipos_reducidos

    def mostrar_equipo(self, id: int) -> Equipo:
        for equipo in self.equipos:
            if id == equipo.id:
                return equipo
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id} no existe",
        )

    def agregar_integrante(
        self, id: int, integrante_nuevo: AgregarIntegrante
    ) -> Integrante:
        for equipo in self.equipos:
            if equipo.id == id:
                integrante = Integrante(
                    id=len(equipo.integrantes) + 1,
                    apodo=integrante_nuevo.apodo,
                    pokemon=PokemonReducido(
                        id=integrante_nuevo.id_pokemon,
                        nombre=nombre_por_pokemon_id(
                            integrante_nuevo.id_pokemon, "data/pokemon.csv"
                        ),
                        imagen=f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/%7Bintegrante_nuevo.id_pokemon%7D.png",
                        tipos=tomar_todos_tipos_id_pokemon(
                            integrante_nuevo.id_pokemon,
                            "data/type_names.csv",
                            "data/pokemon_types.csv",
                        ),
                    ),
                    movimientos=[],
                )
                equipo.integrantes.append(integrante)
        return integrante

    def eliminar_equipo(self, id: int) -> Equipo:
        for equipo in self.equipos:
            if equipo.id == id:
                self.equipos.remove(equipo)
                return equipo
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id} no existe",
        )

    def eliminar_integrante(self, id: int, integrante_id: int) -> Equipo:
        for equipo in self.equipos:
            if equipo.id == id:
                for integrante in equipo.integrantes:
                    if integrante.id == integrante_id:
                        equipo.integrantes.remove(integrante)
                        return integrante
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"El integrante con id {integrante_id} no se encontró en el equipo {id}",
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id} no existe",
        )
