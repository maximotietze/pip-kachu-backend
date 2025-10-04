from models.pokemon import Pokemon, PokemonEvolucion, TipoPokemon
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


# Obtenemos la ruta raíz del repositorio
repository_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))

#Constantes 
LANGUAGE_SPANISH = 7
ATAQUE_ID = 2
DEFENSA_ID = 3
ATAQUE_ESPECIAL_ID = 4
DEFENSA_ESPECIAL_ID = 5
PUNTOS_DE_GOLPE_ID = 1
VELOCIDAD_ID = 6

#Cargamos los csv necesarios 
def seed():
    pokemon = os.path.join(repository_root, "data", "pokemon.csv")
    pokemon_evolutions = os.path.join(repository_root, "data", "pokemon_evolutions.csv")
    pokemon_types = os.path.join(repository_root, "data", "pokemon_types.csv")
    type_names = os.path.join(repository_root, "data", "type_names.csv")
    types_efficacy = os.path.join(repository_root, "data", "type_efficacy.csv")
    move_damage_class_prose = os.path.join(
        repository_root, "data", "move_damage_class_prose.csv"
    )
    move_effect_prose = os.path.join(repository_root, "data", "move_effect_prose.csv")
    moves = os.path.join(repository_root, "data", "moves.csv")
    moves_name = os.path.join(repository_root, "data", "move_names.csv")
    stats = os.path.join(repository_root, "data", "pokemon_stats.csv")

    #Llamamos a las funciones 
    cargar_pokemons(
        pokemon, pokemon_evolutions, pokemon_types, stats, type_names, types_efficacy
    )
    cargar_tipos(type_names)
    cargar_movimientos(
        move_damage_class_prose, move_effect_prose, moves, moves_name, type_names
    )



#Argumentos:
            #stats_path (str): Ruta al archivo CSV de stats.
            #pokemon_id (int): ID del Pokémon cuyas estadísticas se desean cargar.
def cargar_estadisticas(stats_path: str, pokemon_id: int) -> Estadistica:
    with open(stats_path, encoding="utf-8") as f:
        # Abrimos el CSV y lo leemos como lista de diccionarios
        stats_csv = list(csv.DictReader(f, delimiter=","))
    #Esta condicion logra que el csv no se carge de golpe 
    if pokemon_id == 1:
        inicio = 0
    else:
        inicio = (pokemon_id - 1) * 6
    fin = inicio + 6
    #Iteramos solo sobre las filas correspondientes al Pokemon
    for stat in stats_csv[inicio:fin]:
        #Comparamos stat_id y asignamos el valor correspondiente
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
    
    #Devolvemos un objeto Estadistica con todos los valores 
    return Estadistica(
        ataque=attack,  # type: ignore
        defensa=defense,  # type: ignore
        ataque_especial=special_attack,  # type: ignore
        defensa_especial=special_defense,  # type: ignore
        puntos_de_golpe=hit_points,  # type: ignore
        velocidad=speed,  # type: ignore
    )


#Carga los movimientos de Pokemon csv y los guarda en la base de datos
def cargar_movimientos(
    move_damage_class_prose_path: str, #Ruta del csv de clases de dañios
    move_effect_prose_path: str,# Ruta al csv de efecto de movimiento 
    moves_path: str,#Ruta del csv con movimiento 
    moves_name_path: str,#Ruta con csv con nombres de movimientos
    types_names_path: str,#Ruta al csv con nombres de tipos 
) -> None:
    movements = []

    #Lectura de CSV
    with open(move_damage_class_prose_path, encoding="utf-8") as f:
        move_damage_class_prose_csv = list(csv.DictReader(f, delimiter=","))
    with open(move_effect_prose_path, encoding="utf-8") as f:
        move_effect_prose_csv = list(csv.DictReader(f, delimiter=","))
    with open(moves_path, encoding="utf-8") as f:
        moves_csv = list(csv.DictReader(f, delimiter=","))
   
    movements_name = nombre_movimiento(moves_name_path)
   #Iteramos sobre todos los movimientos 
    for move in moves_csv:
        move_id = int(move["id"])
        #Buscamos el nombre del movimiento 
        for movement_name in movements_name:
            if movement_name["move_id"] == move_id:
                move_name = movement_name["move_name"]

        types = cargar_tipos(types_names_path)

        #Buscamos el tipo del movimiento 
        for type in types:
            if type.id == int(move["type_id"]):
                move_type = type
       
        #Clase de daño 
        damage_class_id = move["damage_class_id"]
        #Validamos potencia,precision y pp del movimiento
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
        
        #Buscamos la categoria del movimiento en español
        for damage_class in move_damage_class_prose_csv:
            if (
                damage_class["local_language_id"] == str(LANGUAGE_SPANISH)
                and damage_class["move_damage_class_id"] == damage_class_id
            ):
                move_category = damage_class["name"]

        for effect in move_effect_prose_csv:
            if effect["move_effect_id"] == effect_id:
                move_effect = effect["short_effect"]
       #Creamos el objeto Movimiento y lo agregamos a la lista
        movements.append(
            Movimiento(
                id=move_id,
                nombre=move_name,
                tipo=move_type,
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


def cargar_evoluciones_por_pokemon(
    pokemon_id: int, pokemon_evolutions_path: str
) -> list[int]:
    evolutions_id = []
    with open(pokemon_evolutions_path, encoding="utf-8") as f:
        pokemon_evolutions_content = csv.DictReader(f, delimiter=",")
        for evolution_by_pokemon in pokemon_evolutions_content:
            if int(evolution_by_pokemon["id"]) == pokemon_id:
                evolutions_id.append(int(evolution_by_pokemon["evolution_id"]))
    return evolutions_id


def mostrar_evoluciones_por_pokemon(
    evoluciones_id: list[int], pokemon_path: str
) -> list[PokemonEvolucion]:
    evolutions: list[PokemonEvolucion] = []
    with open(pokemon_path, encoding="utf-8") as f:
        pokemons_basic_content = csv.DictReader(f, delimiter=",")
        for pokemon_basic_content in pokemons_basic_content:
            if int(pokemon_basic_content["id"]) in evoluciones_id:
                new_evolution: PokemonEvolucion = PokemonEvolucion(
                    id=int(pokemon_basic_content["id"]),
                    imagen=f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_basic_content["id"]}.png",
                    nombre=str(pokemon_basic_content["identifier"]),
                )
                evolutions.append(new_evolution)
    return evolutions


def cargar_tipos_por_id_Pokemon(pokemon_id: int, pokemon_types_path: str) -> list[int]:
    types_id: list[int] = []
    with open(pokemon_types_path, encoding="utf-8") as f:
        pokemons_types_by_id = csv.DictReader(f, delimiter=",")
        for pokemon_type_by_id in pokemons_types_by_id:
            if int(pokemon_type_by_id["pokemon_id"]) == pokemon_id:
                types_id.append(int(pokemon_type_by_id["type_id"]))
    return types_id


def nombre_por_id(id: int, type_names_path: str) -> str | None:
    with open(type_names_path, encoding="utf-8") as f:
        nombres_tipos_por_id = csv.DictReader(f, delimiter=",")
        for nombre_tipo_por_id in nombres_tipos_por_id:
            if (
                int(nombre_tipo_por_id["type_id"]) == id
                and int(nombre_tipo_por_id["local_language_id"]) == 7
            ):
                return str(nombre_tipo_por_id["name"])


def debilidades_por_id(id: int, types_efficacy_path: str) -> list[int]:
    id_debilidades: list[int] = []
    with open(types_efficacy_path, encoding="utf-8") as f:
        all_efficacies = csv.DictReader(f, delimiter=",")
        for efficacy in all_efficacies:
            if (
                int(efficacy["target_type_id"]) == id
                and int(efficacy["damage_factor"]) == 200
            ):
                id_debilidades.append(int(efficacy["damage_type_id"]))
    return id_debilidades


def cargar_tipos_y_debilidades(
    pokemon_id: int,
    pokemon_types_path: str,
    type_names_path: str,
    types_efficacy_path: str,
) -> list[TipoPokemon]:
    lista_id_tipos = cargar_tipos_por_id_Pokemon(pokemon_id, pokemon_types_path)
    tipos_pokemon: list[TipoPokemon] = []
    for tipo in lista_id_tipos:
        lista_tipos_nombre = nombre_por_id(tipo, type_names_path)
        lista_debilidades_id = debilidades_por_id(tipo, types_efficacy_path)
        debilidades: list[Tipo] = []
        for debilidad_id in lista_debilidades_id:
            nombre_debilidad = nombre_por_id(debilidad_id, type_names_path)
            nueva_debilidad: Tipo = Tipo(
                id=int(debilidad_id), nombre=str(nombre_debilidad)
            )
            debilidades.append(nueva_debilidad)
        tipo_pokemon: TipoPokemon = TipoPokemon(
            id=int(tipo), nombre=str(lista_tipos_nombre), debilidad=debilidades
        )
        tipos_pokemon.append(tipo_pokemon)
    return tipos_pokemon


def cargar_pokemons(
    pokemon_path: str,
    pokemon_evolutions_path: str,
    pokemon_types_path: str,
    stats_path: str,
    types_names_path: str,
    types_efficacy_path: str,
) -> None:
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
        # cargar evoluciones
        pokemon_evolutions_id = cargar_evoluciones_por_pokemon(
            pokemon_id, pokemon_evolutions_path
        )
        pokemon_evolutions = mostrar_evoluciones_por_pokemon(
            pokemon_evolutions_id, pokemon_path
        )
        # cargar tipos
        pokemon_type = cargar_tipos_y_debilidades(
            pokemon_id, pokemon_types_path, types_names_path, types_efficacy_path
        )
        pokemons.append(
            Pokemon(
                id=pokemon_id,
                nombre=pokemon_name,
                imagen=pokemon_image,
                altura=pokemon_height,
                peso=pokemon_weight,
                tipos=pokemon_type,
                estadisticas=pokemon_stat,
                evoluciones=pokemon_evolutions,
                movimientos_huevo=[],
                movimientos_maquina=[],
                movimientos_nivel=[],
            )
        )

    get_database_pokemons().cargar_pokemons(sorted(pokemons, key=lambda x: x.id))
