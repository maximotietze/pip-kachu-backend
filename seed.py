from models.pokemon import Pokemon, PokemonEvolucion, TipoPokemon, PokemonMovimiento
from models.tipo import Tipo
from models.movimiento import Movimiento, MovimientoReducido
from models.estadisticas import Estadistica
import csv
import os
from dependencies.dependencies import (
    get_database_pokemons,
    get_database_movimientos,
)

# Obtener la ruta del directorio raíz del repositorio
repository_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))

# Constantes para los IDs de los lenguajes y estadísticas
LANGUAGE_SPANISH = 7
ATAQUE_ID = 2
DEFENSA_ID = 3
ATAQUE_ESPECIAL_ID = 4
DEFENSA_ESPECIAL_ID = 5
PUNTOS_DE_GOLPE_ID = 1
VELOCIDAD_ID = 6


# Función principal para cargar los datos desde los archivos CSV
def seed():
    # Variables con las rutas de los archivos CSV
    pokemon = os.path.join(repository_root, "data", "pokemon.csv")
    pokemon_evolutions = os.path.join(repository_root, "data", "pokemon_evolutions.csv")
    pokemon_types = os.path.join(repository_root, "data", "pokemon_types.csv")
    pokemon_moves = os.path.join(repository_root, "data", "pokemon_moves.csv")
    type_names = os.path.join(repository_root, "data", "type_names.csv")
    types_efficacy = os.path.join(repository_root, "data", "type_efficacy.csv")
    move_damage_class_prose = os.path.join(
        repository_root, "data", "move_damage_class_prose.csv"
    )
    move_effect_prose = os.path.join(repository_root, "data", "move_effect_prose.csv")
    moves = os.path.join(repository_root, "data", "moves.csv")
    moves_name = os.path.join(repository_root, "data", "move_names.csv")
    stats = os.path.join(repository_root, "data", "pokemon_stats.csv")
    # Cargar los datos en la base de datos
    cargar_pokemons(
        pokemon,
        pokemon_evolutions,
        pokemon_types,
        pokemon_moves,
        stats,
        type_names,
        types_efficacy,
        move_damage_class_prose,
        move_effect_prose,
        moves,
        moves_name,
    )
    cargar_tipos(type_names)
    cargar_movimientos(
        move_damage_class_prose,
        move_effect_prose,
        moves,
        moves_name,
        type_names,
        pokemon,
        pokemon_moves,
    )


# Función para cargar los pokemons a la database
def cargar_pokemons(
    pokemon_path: str,
    pokemon_evolutions_path: str,
    pokemon_types_path: str,
    pokemon_moves_path: str,
    stats_path: str,
    types_names_path: str,
    types_efficacy_path: str,
    move_damage_class_prose_path: str,
    move_effect_prose_path: str,
    moves_path: str,
    moves_name_path: str,
) -> None:
    pokemons: list[Pokemon] = []  # Creo la lista vacia de tipo Pokemon
    # Cargar movimientos reducidos
    movimientos_reducidos: list[MovimientoReducido] = lista_movimientos_reducido(
        move_damage_class_prose_path,
        move_effect_prose_path,
        moves_path,
        moves_name_path,
        types_names_path,
    )
    with open(pokemon_path, encoding="utf-8") as f1, open(
        pokemon_moves_path, encoding="utf-8"
    ) as f2:  # Abro los archivos de pokemons y pokemon_moves
        pokemons_csv = csv.DictReader(f1, delimiter=",")
        pokemon_moves_csv = csv.DictReader(f2, delimiter=",")
        # Creamos un índice para acceder rápidamente a los movimientos por pokemon_id
        pokemon_index = {}
        for pokemon in pokemon_moves_csv:
            pokemon_id = int(pokemon["pokemon_id"])
            move_id = int(pokemon["move_id"])
            pokemon_move_method = int(pokemon["pokemon_move_method_id"])
            version_group_id = int(pokemon["version_group_id"])
            formato = {
                "move_id": move_id,
                "pokemon_move_method_id": pokemon_move_method,
                "version_group_id": version_group_id,
            }
            if pokemon_id not in pokemon_index:
                pokemon_index[pokemon_id] = []
            pokemon_index[pokemon_id].append(formato)
        # Cargamos los pokemons en la lista
        for pokemon in pokemons_csv:
            pokemon_id = int(pokemon["id"])
            pokemon_name = pokemon["identifier"]
            pokemon_image = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
            pokemon_height = int(pokemon["height"]) / 10
            pokemon_weight = int(pokemon["weight"]) / 10
            # Cargamos las estadísticas del pokemon
            pokemon_stat = cargar_estadisticas(stats_path, pokemon_id)
            # Buscamos las evoluciones del pokemon en el índice
            pokemon_evolutions_id = cargar_evoluciones_por_pokemon(
                pokemon_id, pokemon_evolutions_path
            )
            # Creamos la lista de evoluciones del pokemon y la cargamos
            pokemon_evolutions = mostrar_evoluciones_por_pokemon(
                pokemon_evolutions_id, pokemon_path
            )
            # Cargamos tipos y debilidades del pokemon
            pokemon_type = cargar_tipos_y_debilidades(
                pokemon_id, pokemon_types_path, types_names_path, types_efficacy_path
            )
            # Listas de los movimientos que aprende el pokemon
            lista_huevo = []
            lista_maquina = []
            lista_nivel = []
            huevo_ids = set()
            maquina_ids = set()
            nivel_ids = set()
            # Buscamos los movimientos del Pokemon en el índice
            if pokemon_id in pokemon_index:
                for dict in pokemon_index[pokemon_id]:
                    pokemon_move_method = dict["pokemon_move_method_id"]
                    for move in movimientos_reducidos:
                        if (
                            move.id == dict["move_id"]
                        ):  # Si el id del movimiento coincide
                            if (
                                move.id not in huevo_ids and pokemon_move_method == 2
                            ):  # Primera condicion para que no se repitan en la lista
                                lista_huevo.append(move)
                                huevo_ids.add(move.id)
                            if (
                                move.id not in maquina_ids and pokemon_move_method == 4
                            ):  # Primera condicion para que no se repitan en la lista
                                lista_maquina.append(move)
                                maquina_ids.add(move.id)
                            if (
                                move.id not in nivel_ids and pokemon_move_method == 1
                            ):  # Primera condicion para que no se repitan en la lista
                                lista_nivel.append(move)
                                nivel_ids.add(move.id)
            # Creamos el objeto Pokemon y lo appendeamos a la lista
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
                    movimientos_huevo=lista_huevo,
                    movimientos_maquina=lista_maquina,
                    movimientos_nivel=lista_nivel,
                )
            )
        get_database_pokemons().cargar_pokemons(
            sorted(pokemons, key=lambda x: x.id)
        )  # Ordenamos la lista por id y la cargamos en la base de datos


# Funcion que carga las estadisticas de un pokemon
def cargar_estadisticas(stats_path: str, pokemon_id: int) -> Estadistica:
    with open(stats_path, encoding="utf-8") as f:  # Abro el archivo de estadisticas
        stats_csv = csv.DictReader(f, delimiter=",")
        for (
            stat
        ) in stats_csv:  # Recorro el archivo buscando las estadisticas del pokemon
            if stat["pokemon_id"] == str(pokemon_id):  # Si el id del pokemon coincide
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
            else:  # Si no coincide el id del pokemon
                continue
        return Estadistica(
            ataque=attack,  # type: ignore
            defensa=defense,  # type: ignore
            ataque_especial=special_attack,  # type: ignore
            defensa_especial=special_defense,  # type: ignore
            puntos_de_golpe=hit_points,  # type: ignore
            velocidad=speed,  # type: ignore
        )  # Retorno el objeto Estadistica


# Funcion que busca las id de las evoluciones de un pokemon
def cargar_evoluciones_por_pokemon(
    pokemon_id: int, pokemon_evolutions_path: str
) -> list[int]:
    evolutions_id = []  # Lista vacia para guardar las id de las evoluciones
    with open(
        pokemon_evolutions_path, encoding="utf-8"
    ) as f:  # Abro el archivo de evoluciones
        pokemon_evolutions_content = csv.DictReader(f, delimiter=",")
        for evolution_by_pokemon in pokemon_evolutions_content:
            if int(evolution_by_pokemon["id"]) == pokemon_id:
                evolutions_id.append(int(evolution_by_pokemon["evolution_id"]))
    return evolutions_id


# Funcion que carga las evoluciones de un pokemon
def mostrar_evoluciones_por_pokemon(
    evoluciones_id: list[int], pokemon_path: str
) -> list[PokemonEvolucion]:
    evolutions: list[PokemonEvolucion] = []
    with open(pokemon_path, encoding="utf-8") as f:  # Abro el archivo de pokemons
        pokemons_basic_content = csv.DictReader(f, delimiter=",")
        for pokemon_basic_content in pokemons_basic_content:
            if (
                int(pokemon_basic_content["id"]) in evoluciones_id
            ):  # Si la id del pokemon esta en la lista de id de evoluciones
                new_evolution: PokemonEvolucion = PokemonEvolucion(
                    id=int(pokemon_basic_content["id"]),
                    imagen=f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_basic_content["id"]}.png",
                    nombre=str(pokemon_basic_content["identifier"]),
                )  # Creo el objeto PokemonEvolucion
                evolutions.append(new_evolution)
    return evolutions


# Funcion que busca las id de los tipos de un pokemon
def cargar_tipos_por_id_Pokemon(pokemon_id: int, pokemon_types_path: str) -> list[int]:
    types_id: list[int] = []  # Lista vacia para guardar las id de los tipos
    with open(
        pokemon_types_path, encoding="utf-8"
    ) as f:  # Abro el archivo de las id de los tipos
        pokemons_types_by_id = csv.DictReader(f, delimiter=",")
        for pokemon_type_by_id in pokemons_types_by_id:
            if int(pokemon_type_by_id["pokemon_id"]) == pokemon_id:
                types_id.append(int(pokemon_type_by_id["type_id"]))
    return types_id


# Funcion que busca el nombre de un tipo por su id
def nombre_por_id(id: int, type_names_path: str) -> str | None:
    with open(
        type_names_path, encoding="utf-8"
    ) as f:  # Abro el archivo de nombres de tipos
        nombres_tipos_por_id = csv.DictReader(f, delimiter=",")
        for nombre_tipo_por_id in nombres_tipos_por_id:
            if (
                int(nombre_tipo_por_id["type_id"]) == id
                and int(nombre_tipo_por_id["local_language_id"]) == 7
            ):
                return str(nombre_tipo_por_id["name"])


# Funcion que busca las id de las debilidades de un tipo por su id
def debilidades_por_id(id: int, types_efficacy_path: str) -> list[int]:
    id_debilidades: list[int] = []  # Lista vacia para guardar las id de las debilidades
    with open(
        types_efficacy_path, encoding="utf-8"
    ) as f:  # Abro el archivo de eficacia de tipos
        all_efficacies = csv.DictReader(f, delimiter=",")
        for efficacy in all_efficacies:
            if (
                int(efficacy["target_type_id"]) == id
                and int(efficacy["damage_factor"]) == 200
            ):
                id_debilidades.append(int(efficacy["damage_type_id"]))
    return id_debilidades


# Funcion que carga los tipos y debilidades de un pokemon
def cargar_tipos_y_debilidades(
    pokemon_id: int,
    pokemon_types_path: str,
    type_names_path: str,
    types_efficacy_path: str,
) -> list[TipoPokemon]:
    lista_id_tipos = cargar_tipos_por_id_Pokemon(
        pokemon_id, pokemon_types_path
    )  # Lista de id de los tipos del pokemon
    tipos_pokemon: list[TipoPokemon] = (
        []
    )  # Lista vacia para guardar los tipos del pokemon
    for tipo in lista_id_tipos:
        lista_tipos_nombre = nombre_por_id(tipo, type_names_path)  # Nombre del tipo
        lista_debilidades_id = debilidades_por_id(
            tipo, types_efficacy_path
        )  # Lista de id de las debilidades del tipo
        debilidades: list[Tipo] = (
            []
        )  # Lista vacia para guardar las debilidades del tipo
        for debilidad_id in lista_debilidades_id:
            nombre_debilidad = nombre_por_id(debilidad_id, type_names_path)
            nueva_debilidad: Tipo = Tipo(
                id=int(debilidad_id), nombre=str(nombre_debilidad)
            )  # Creo el objeto Tipo
            debilidades.append(nueva_debilidad)
        tipo_pokemon: TipoPokemon = TipoPokemon(
            id=int(tipo), nombre=str(lista_tipos_nombre), debilidad=debilidades
        )  # Creo el objeto TipoPokemon
        tipos_pokemon.append(tipo_pokemon)
    return tipos_pokemon


# Funcion que carga los movimientos a la database
def cargar_movimientos(
    move_damage_class_prose_path: str,
    move_effect_prose_path: str,
    moves_path: str,
    moves_name_path: str,
    types_names_path: str,
    pokemon_path: str,
    pokemon_moves_path: str,
):
    movements: list[Movimiento] = []  # Creo la lista vacia de tipo Movimiento
    # Cargar movimientos reducidos para reusarlos y no volver a recorrer los archivos
    movimientos_reducidos = lista_movimientos_reducido(
        move_damage_class_prose_path,
        move_effect_prose_path,
        moves_path,
        moves_name_path,
        types_names_path,
    )

    pokemons_movimiento = lista_pokemons_movimientos(
        pokemon_path
    )  # Lista de pokemons para los movimientos_huevo/nivel/maquina
    with open(
        pokemon_moves_path, encoding="utf-8"
    ) as f:  # Abro el archivo de pokemon_moves
        pokemon_moves_csv = csv.DictReader(f, delimiter=",")

        move_index = (
            {}
        )  # Creo un índice para acceder rápidamente a los pokemons por move_id
        for move in pokemon_moves_csv:
            move_id = int(move["move_id"])
            pokemon_id = int(move["pokemon_id"])
            pokemon_move_method = int(move["pokemon_move_method_id"])
            version_group_id = int(move["version_group_id"])
            formato = {
                "pokemon_id": pokemon_id,
                "pokemon_move_method_id": pokemon_move_method,
                "version_group_id": version_group_id,
            }
            if move_id not in move_index:
                move_index[move_id] = []
            move_index[move_id].append(formato)
        # Cargamos los movimientos en la lista
        for move in movimientos_reducidos:
            lista_huevo = []
            lista_maquina = []
            lista_nivel = []
            huevo_ids = set()
            maquina_ids = set()
            nivel_ids = set()
            # Buscamos los pokemons del movimiento en el índice
            if move.id in move_index:
                for dict in move_index[move.id]:
                    pokemon_id = dict["pokemon_id"]
                    pokemon_move_method = dict["pokemon_move_method_id"]
                    for pokemon in pokemons_movimiento:
                        if pokemon.id == pokemon_id:
                            if (
                                pokemon_move_method == 2 and pokemon.id not in huevo_ids
                            ):  # Primera condicion para que no se repitan en la lista
                                lista_huevo.append(pokemon)
                                huevo_ids.add(pokemon.id)
                            if (
                                pokemon_move_method == 4
                                and pokemon.id not in maquina_ids
                            ):  # Primera condicion para que no se repitan en la lista
                                lista_maquina.append(pokemon)
                                maquina_ids.add(pokemon.id)
                            if (
                                pokemon_move_method == 1 and pokemon.id not in nivel_ids
                            ):  # Primera condicion para que no se repitan en la lista
                                lista_nivel.append(pokemon)
                                nivel_ids.add(pokemon.id)

            movements.append(
                Movimiento(
                    id=move.id,
                    nombre=move.nombre,
                    tipo=move.tipo,
                    categoria=move.categoria,
                    potencia=move.potencia,
                    precision=move.precision,
                    usos=move.usos,
                    efecto=move.efecto,
                    pokemon_por_huevo=lista_huevo,
                    pokemon_por_maquina=lista_maquina,
                    pokemon_por_nivel=lista_nivel,
                )
            )  # Creo el objeto Movimiento y lo appendeo a la lista
        get_database_movimientos().cargar_movimientos(
            sorted(movements, key=lambda x: x.id)
        )  # Ordenamos la lista por id y la cargamos en la base de datos


# Funcion que carga los nombres de los movimientos en español
def nombre_movimiento(moves_name_path: str) -> list:
    moves = []  # Lista vacia para guardar los nombres de los movimientos
    with open(
        moves_name_path, encoding="utf-8"
    ) as f:  # Abro el archivo de nombres de movimientos
        moves_name_csv = csv.DictReader(f, delimiter=",")

        for move in moves_name_csv:
            if move["local_language_id"] == str(LANGUAGE_SPANISH):
                move_id = int(move["move_id"])
                move_name = move["name"]
                moves.append({"move_id": move_id, "move_name": move_name})

        return moves


# Funcion que carga los pokemons para los movimientos/huevo/nivel/maquina
def lista_pokemons_movimientos(pokemon_path: str) -> list[PokemonMovimiento]:
    pokemons_movimiento: list[PokemonMovimiento] = (
        []
    )  # Creo la lista vacia de tipo PokemonMovimiento
    with open(pokemon_path, encoding="utf-8") as f:  # Abro el archivo de pokemons
        pokemons_csv = csv.DictReader(f, delimiter=",")
        # Recorro el archivo y cargo los pokemons en la lista
        for pokemon in pokemons_csv:
            pokemon_id = int(pokemon["id"])
            pokemon_image = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
            pokemon_name = pokemon["identifier"]
            pokemon_height = int(pokemon["height"]) / 10
            pokemon_weight = int(pokemon["weight"]) / 10

            pokemons_movimiento.append(
                PokemonMovimiento(
                    id=pokemon_id,
                    nombre=pokemon_name,
                    imagen=pokemon_image,
                    altura=pokemon_height,
                    peso=pokemon_weight,
                )
            )  # Creo el objeto PokemonMovimiento y lo appendeo a la lista
        return pokemons_movimiento


# Funcion que carga los movimientos reducidos
def lista_movimientos_reducido(
    move_damage_class_prose_path: str,
    move_effect_prose_path: str,
    moves_path: str,
    moves_name_path: str,
    types_names_path: str,
) -> list[MovimientoReducido]:
    movimientos: list[MovimientoReducido] = (
        []
    )  # Creo la lista vacia de tipo MovimientoReducido
    with open(moves_path, encoding="utf-8") as f1:  # Abro el archivo de movimientos
        moves_csv = csv.DictReader(f1, delimiter=",")

        movements_name = nombre_movimiento(
            moves_name_path
        )  # Lista de nombres de movimientos en español
        types = cargar_tipos(types_names_path)  # Lista de tipos
        # Recorro el archivo y cargo los movimientos en la lista
        for move in moves_csv:
            move_id = int(move["id"])
            for movement_name in movements_name:
                if movement_name["move_id"] == move_id:
                    move_name = movement_name["move_name"]

            for type in types:
                if type.id == int(move["type_id"]):
                    move_type = type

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

            with open(
                move_damage_class_prose_path, encoding="utf-8"
            ) as f1:  # Abro el archivo de categorias de movimientos
                move_damage_class_prose_csv = csv.DictReader(f1, delimiter=",")
                for (
                    damage_class
                ) in (
                    move_damage_class_prose_csv
                ):  # Recorro el archivo buscando la categoria del movimiento
                    if (
                        damage_class["local_language_id"] == str(LANGUAGE_SPANISH)
                        and damage_class["move_damage_class_id"] == damage_class_id
                    ):
                        move_category = damage_class["name"]

            with open(
                move_effect_prose_path, encoding="utf-8"
            ) as f2:  # Abro el archivo de efectos de movimientos
                move_effect_prose_csv = csv.DictReader(f2, delimiter=",")
                for (
                    effect
                ) in (
                    move_effect_prose_csv
                ):  # Recorro el archivo buscando el efecto del movimiento
                    if effect["move_effect_id"] == effect_id:
                        move_effect = effect["short_effect"]

            movimientos.append(
                MovimientoReducido(
                    id=move_id,
                    nombre=move_name,
                    tipo=move_type,
                    categoria=move_category,
                    potencia=move_power,
                    precision=move_accuracy,
                    usos=move_pp,
                    efecto=move_effect,
                )
            )  # Creo el objeto MovimientoReducido y lo appendeo a la lista
    return movimientos


# Funcion que carga los tipos
def cargar_tipos(types_names_path: str) -> list[Tipo]:
    types = []  # Lista vacia para guardar los tipos
    with open(
        types_names_path, encoding="utf-8"
    ) as f:  # Abro el archivo de nombres de tipos
        types_names_csv = csv.DictReader(f, delimiter=",")

        for type in types_names_csv:
            if type["local_language_id"] == str(LANGUAGE_SPANISH):
                type_id = int(type["type_id"])
                type_name = type["name"]
                types.append(
                    Tipo(id=type_id, nombre=type_name)
                )  # Creo el objeto Tipo y lo appendeo a la lista
        return types
