from models.pokemon import Pokemon
from models.tipo import Tipo
from models.movimiento import Movimiento
from models.estadisticas import Estadistica
import csv
import os
from dependencies.dependencies import get_database


repository_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))

TYPE_NAMES_SPANISH = 7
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
    stats = os.path.join(repository_root, "data", "pokemon_stats.csv")

    cargar_pokemons(pokemon, stats)
    cargar_tipos(type_names)
    cargar_movimientos(move_damage_class_prose, move_effect_prose, moves)


def cargar_estadisticas(stats_path, pokemon_id):
    with open(stats_path, encoding="utf-8") as f:
        stats_csv = list(csv.DictReader(f, delimiter=","))
    for stat in stats_csv:
        if stat["pokemon_id"] == str(pokemon_id):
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
        ataque=attack,
        defensa=defense,
        ataque_especial=special_attack,
        defensa_especial=special_defense,
        puntos_de_golpe=hit_points,
        velocidad=speed,
    )


def cargar_movimientos(
    move_damage_class_prose_path, move_effect_prose_path, moves_path
) -> None:
    movements = []
    with open(move_damage_class_prose_path, encoding="utf-8") as f:
        move_damage_class_prose_csv = list(csv.DictReader(f, delimiter=","))
    with open(move_effect_prose_path, encoding="utf-8") as f:
        move_effect_prose_csv = list(csv.DictReader(f, delimiter=","))
    with open(moves_path, encoding="utf-8") as f:
        moves_csv = list(csv.DictReader(f, delimiter=","))

    for move in moves_csv:
        move_id = int(move["id"])
        move_name = move["identifier"]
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
                damage_class["local_language_id"] == str(TYPE_NAMES_SPANISH)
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


def cargar_tipos(types_names_path) -> list[Tipo]:
    types = []
    with open(types_names_path, encoding="utf-8") as f:
        types_names_csv = list(csv.DictReader(f, delimiter=","))

    for type in types_names_csv:
        if type["local_language_id"] == str(TYPE_NAMES_SPANISH):
            type_id = int(type["type_id"])
            type_name = type["name"]
            types.append(Tipo(id=type_id, nombre=type_name))

    return types


def cargar_pokemons(pokemon_path, stats_path) -> None:
    pokemons = []
    with open(pokemon_path, encoding="utf-8") as f:
        pokemons_csv = list(csv.DictReader(f, delimiter=","))

    for pokemon in pokemons_csv:
        pokemon_id = int(pokemon["id"])
        pokemon_name = pokemon["identifier"]
        pokemon_image = f"https=//raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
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

    get_database().cargar_pokemons(sorted(pokemons, key=lambda x: x.id))
