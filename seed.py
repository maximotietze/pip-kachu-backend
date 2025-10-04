from models.pokemon import Pokemon
from models.tipo import Tipo
from models.movimiento import Movimiento
from models.estadisticas import Estadistica
import csv
import os
from dependencies.dependencies import (
    get_database_pokemons,
    get_database_equipos,
    get_database_movimientos,
)


repository_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))

LANGUAGE_SPANISH = 7
ATAQUE_ID = 2
DEFENSA_ID = 3
ATAQUE_ESPECIAL_ID = 4
DEFENSA_ESPECIAL_ID = 5
PUNTOS_DE_GOLPE_ID = 1
VELOCIDAD_ID = 6


def seed():
    pokemon = os.path.join(repository_root, "data", "pokemon.csv")
    type_names = os.path.join(repository_root, "data", "type_names.csv")
    move_damage_class_prose = os.path.join(
        repository_root, "data", "move_damage_class_prose.csv"
    )
    move_effect_prose = os.path.join(repository_root, "data", "move_effect_prose.csv")
    moves = os.path.join(repository_root, "data", "moves.csv")
    moves_name = os.path.join(repository_root, "data", "move_names.csv")
    stats = os.path.join(repository_root, "data", "pokemon_stats.csv")

    cargar_pokemons(pokemon, stats)
    cargar_tipos(type_names)
    cargar_movimientos(move_damage_class_prose, move_effect_prose, moves, moves_name)


def cargar_estadisticas(stats_path: str, pokemon_id: int) -> Estadistica:
    with open(stats_path, encoding="utf-8") as f:
        stats_csv = list(csv.DictReader(f, delimiter=","))
    if pokemon_id == 1:
        inicio = 0
    else:
        inicio = (pokemon_id - 1) * 6
    fin = inicio + 6
    for stat in stats_csv[inicio:fin]:
        if stat["stat_id"] == str(ATAQUE_ID):
            attack = stat["base_stat"]
        if stat["stat_id"] == str(DEFENSA_ID):
            defense = stat["base_stat"]
        if stat["stat_id"] == str(ATAQUE_ESPECIAL_ID):
            special_attack = stat["base_stat"]
        if stat["stat_id"] == str(DEFENSA_ESPECIAL_ID):
            special_defense = stat["base_stat"]
        if stat["stat_id"] == str(PUNTOS_DE_GOLPE_ID):
            hit_points = stat["base_stat"]
        if stat["stat_id"] == str(VELOCIDAD_ID):
            speed = stat["base_stat"]
    return Estadistica(
        ataque=attack,  # type: ignore
        defensa=defense,  # type: ignore
        ataque_especial=special_attack,  # type: ignore
        defensa_especial=special_defense,  # type: ignore
        puntos_de_golpe=hit_points,  # type: ignore
        velocidad=speed,  # type: ignore
    )


def cargar_movimientos(
    move_damage_class_prose_path: str,
    move_effect_prose_path: str,
    moves_path: str,
    moves_name_path: str,
) -> None:
    movements = []
    with open(move_damage_class_prose_path, encoding="utf-8") as f:
        move_damage_class_prose_csv = list(csv.DictReader(f, delimiter=","))
    with open(move_effect_prose_path, encoding="utf-8") as f:
        move_effect_prose_csv = list(csv.DictReader(f, delimiter=","))
    with open(moves_path, encoding="utf-8") as f:
        moves_csv = list(csv.DictReader(f, delimiter=","))

    movements_name = nombre_movimiento(moves_name_path)

    for move in moves_csv:
        move_id = int(move["id"])
        for movement_name in movements_name:
            if movement_name["move_id"] == move_id:
                move_name = movement_name["move_name"]

        damage_class_id = move["damage_class_id"]

        if move["power"] == "":
            move_power = 0
        else:
            move_power = int(move["power"])
        if move["accuracy"] == "":
            move_accuracy = 0
        else:
            move_accuracy = int(move["accuracy"])
        if move["pp"] == "":
            move_pp = 0
        else:
            move_pp = int(move["pp"])

        effect_id = move["effect_id"]

        for damage_class in move_damage_class_prose_csv:
            if (
                damage_class["local_language_id"] == str(LANGUAGE_SPANISH)
                and damage_class["move_damage_class_id"] == damage_class_id
            ):
                move_category = damage_class["name"]

        for effect in move_effect_prose_csv:
            if effect["move_effect_id"] == effect_id:
                move_effect = effect["short_effect"]

        movements.append(
            Movimiento(
                id=move_id,
                nombre=move_name,
                tipo=[],
                categoria=move_category,
                potencia=move_power,
                precision=move_accuracy,
                usos=move_pp,
                efecto=move_effect,
                pokemon_por_huevo=[],
                pokemon_por_maquina=[],
                pokemon_por_nivel=[],
            )
        )
    get_database_movimientos().cargar_movimientos(sorted(movements, key=lambda x: x.id))


def nombre_movimiento(moves_name_path: str) -> list:
    moves = []
    with open(moves_name_path, encoding="utf-8") as f:
        moves_name_csv = list(csv.DictReader(f, delimiter=","))

    for move in moves_name_csv:
        if move["local_language_id"] == str(LANGUAGE_SPANISH):
            move_id = int(move["move_id"])
            move_name = move["name"]
            moves.append({"move_id": move_id, "move_name": move_name})

    return moves


def cargar_tipos(types_names_path: str) -> list[Tipo]:
    types = []
    with open(types_names_path, encoding="utf-8") as f:
        types_names_csv = list(csv.DictReader(f, delimiter=","))

    for type in types_names_csv:
        if type["local_language_id"] == str(LANGUAGE_SPANISH):
            type_id = int(type["type_id"])
            type_name = type["name"]
            types.append(Tipo(id=type_id, nombre=type_name))

    return types


def cargar_pokemons(pokemon_path: str, stats_path: str) -> None:
    pokemons = []
    with open(pokemon_path, encoding="utf-8") as f:
        pokemons_csv = list(csv.DictReader(f, delimiter=","))

    for pokemon in pokemons_csv:
        pokemon_id = int(pokemon["id"])
        pokemon_name = pokemon["identifier"]
        pokemon_image = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
        pokemon_height = int(pokemon["height"]) / 10
        pokemon_weight = int(pokemon["weight"]) / 10
        pokemon_stat = cargar_estadisticas(stats_path, pokemon_id)

        pokemons.append(
            Pokemon(
                id=pokemon_id,
                nombre=pokemon_name,
                imagen=pokemon_image,
                altura=pokemon_height,
                peso=pokemon_weight,
                tipos=[],
                estadisticas=pokemon_stat,
                evoluciones=[],
                movimientos_huevo=[],
                movimientos_maquina=[],
                movimientos_nivel=[],
            )
        )

    get_database_pokemons().cargar_pokemons(sorted(pokemons, key=lambda x: x.id))
