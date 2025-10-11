from models.pokemon import Pokemon, PokemonEvolucion, TipoPokemon
from models.tipo import Tipo
from models.movimiento import Movimiento, MovimientoReducido, PokemonMovimiento
from models.estadisticas import Estadistica
import csv
import os
from dependencies.dependencies import (
    get_database_pokemons,
    get_database_equipos,
    get_database_movimientos,
)

# Obtener la ruta del directorio raíz del repositorio
ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))

# Constantes para los IDs de los lenguajes y estadísticas
LENGUAJE_ID = 7  # Español
ATAQUE_ID = 2
DEFENSA_ID = 3
ATAQUE_ESPECIAL_ID = 4
DEFENSA_ESPECIAL_ID = 5
PUNTOS_DE_GOLPE_ID = 1
VELOCIDAD_ID = 6


# Función principal para cargar los datos desde los archivos CSV
def seed():
    # Variables con las rutas de los archivos CSV
    pokemon = os.path.join(ruta_repositorio, "data", "pokemon.csv")
    pokemon_evoluciones = os.path.join(
        ruta_repositorio, "data", "pokemon_evolutions.csv"
    )
    pokemon_tipos = os.path.join(ruta_repositorio, "data", "pokemon_types.csv")
    pokemon_movimientos = os.path.join(ruta_repositorio, "data", "pokemon_moves.csv")
    pokemon_estadisticas = os.path.join(ruta_repositorio, "data", "pokemon_stats.csv")
    tipo_nombres = os.path.join(ruta_repositorio, "data", "type_names.csv")
    tipos_eficacia = os.path.join(ruta_repositorio, "data", "type_efficacy.csv")
    move_damage_class_prose = os.path.join(
        ruta_repositorio, "data", "move_damage_class_prose.csv"
    )  # No traduzco esta variable porque tiene un nombre raro
    move_effect_prose = os.path.join(
        ruta_repositorio, "data", "move_effect_prose.csv"
    )  # No traduzco esta variable porque tiene un nombre raro
    movimientos = os.path.join(ruta_repositorio, "data", "moves.csv")
    movimientos_nombres = os.path.join(ruta_repositorio, "data", "move_names.csv")
    # Cargar los datos en la base de datos
    cargar_pokemons(
        pokemon,
        pokemon_evoluciones,
        pokemon_tipos,
        pokemon_movimientos,
        pokemon_estadisticas,
        tipo_nombres,
        tipos_eficacia,
        move_damage_class_prose,
        move_effect_prose,
        movimientos,
        movimientos_nombres,
    )
    cargar_tipos(tipo_nombres)
    cargar_movimientos(
        move_damage_class_prose,
        move_effect_prose,
        movimientos,
        movimientos_nombres,
        tipo_nombres,
        pokemon,
        pokemon_movimientos,
    )


# Función para cargar los pokemons a la database
def cargar_pokemons(
    pokemon_ruta: str,
    pokemon_evoluciones_ruta: str,
    pokemon_tipos_ruta: str,
    pokemon_movimientos_ruta: str,
    pokemon_estadisticas_ruta: str,
    tipo_nombres_ruta: str,
    tipos_eficacia_ruta: str,
    move_damage_class_prose_ruta: str,
    move_effect_prose_ruta: str,
    movimientos_ruta: str,
    movimientos_nombres_ruta: str,
) -> None:
    pokemons: list[Pokemon] = []  # Creo la lista vacia de tipo Pokemon
    # Cargar movimientos reducidos
    movimientos_reducidos: list[MovimientoReducido] = lista_movimientos_reducido(
        move_damage_class_prose_ruta,
        move_effect_prose_ruta,
        movimientos_ruta,
        movimientos_nombres_ruta,
        tipo_nombres_ruta,
    )
    with open(pokemon_ruta, encoding="utf-8") as f1, open(
        pokemon_movimientos_ruta, encoding="utf-8"
    ) as f2:  # Abro los archivos de pokemons y pokemon_moves
        pokemons_csv = csv.DictReader(f1, delimiter=",")
        pokemon_movimientos_csv = csv.DictReader(f2, delimiter=",")
        # Creamos un índice para acceder rápidamente a los movimientos por pokemon_id
        pokemon_indice = {}
        for pokemon in pokemon_movimientos_csv:
            pokemon_id = int(pokemon["pokemon_id"])
            movimiento_id = int(pokemon["move_id"])
            pokemon_movimiento_metodo = int(pokemon["pokemon_move_method_id"])
            version_group_id = int(pokemon["version_group_id"])
            formato = {
                "move_id": movimiento_id,
                "pokemon_move_method_id": pokemon_movimiento_metodo,
                "version_group_id": version_group_id,
            }
            if pokemon_id not in pokemon_indice:
                pokemon_indice[pokemon_id] = []
            pokemon_indice[pokemon_id].append(formato)
        # Cargamos los pokemons en la lista
        for pokemon in pokemons_csv:
            pokemon_id = int(pokemon["id"])
            pokemon_nombre = pokemon["identifier"]
            pokemon_imagen = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
            pokemon_altura = int(pokemon["height"]) / 10
            pokemon_peso = int(pokemon["weight"]) / 10
            # Cargamos las estadísticas del pokemon
            pokemon_estadistica = cargar_estadisticas(
                pokemon_estadisticas_ruta, pokemon_id
            )
            # Buscamos las evoluciones del pokemon en el índice
            pokemon_evoluciones_id = cargar_evoluciones_por_pokemon(
                pokemon_id, pokemon_evoluciones_ruta
            )
            # Creamos la lista de evoluciones del pokemon y la cargamos
            pokemon_evoluciones = mostrar_evoluciones_por_pokemon(
                pokemon_evoluciones_id, pokemon_ruta
            )
            # Cargamos tipos y debilidades del pokemon
            pokemon_tipo = cargar_tipos_y_debilidades(
                pokemon_id, pokemon_tipos_ruta, tipo_nombres_ruta, tipos_eficacia_ruta
            )
            # Listas de los movimientos que aprende el pokemon
            lista_huevo = []
            lista_maquina = []
            lista_nivel = []
            # Conjuntos para evitar duplicados, y en vez de listas, set() para acceder mas rapido
            huevo_ids = set()
            maquina_ids = set()
            nivel_ids = set()
            # Buscamos los movimientos del Pokemon en el índice
            if pokemon_id in pokemon_indice:
                for dict in pokemon_indice[pokemon_id]:
                    movimiento_id = dict["move_id"]
                    pokemon_movimiento_metodo = dict["pokemon_move_method_id"]
                    for movimiento in movimientos_reducidos:
                        if (
                            movimiento.id == movimiento_id
                        ):  # Si el id del movimiento coincide
                            if (
                                pokemon_movimiento_metodo == 2
                                and movimiento.id not in huevo_ids
                            ):  # Segunda condicion para que no se repitan en la lista
                                lista_huevo.append(movimiento)
                                huevo_ids.add(movimiento.id)
                            if (
                                pokemon_movimiento_metodo == 4
                                and movimiento.id not in maquina_ids
                            ):  # Segunda condicion para que no se repitan en la lista
                                lista_maquina.append(movimiento)
                                maquina_ids.add(movimiento.id)
                            if (
                                pokemon_movimiento_metodo == 1
                                and movimiento.id not in nivel_ids
                            ):  # Segunda condicion para que no se repitan en la lista
                                lista_nivel.append(movimiento)
                                nivel_ids.add(movimiento.id)
            # Creamos el objeto Pokemon y lo appendeamos a la lista
            pokemons.append(
                Pokemon(
                    id=pokemon_id,
                    nombre=pokemon_nombre,
                    imagen=pokemon_imagen,
                    altura=pokemon_altura,
                    peso=pokemon_peso,
                    tipos=pokemon_tipo,
                    estadisticas=pokemon_estadistica,
                    evoluciones=pokemon_evoluciones,
                    movimientos_huevo=lista_huevo,
                    movimientos_maquina=lista_maquina,
                    movimientos_nivel=lista_nivel,
                )
            )
        get_database_pokemons().cargar_pokemons(
            sorted(pokemons, key=lambda x: x.id)
        )  # Ordenamos la lista por id y la cargamos en la base de datos de pokemons
        get_database_equipos().cargar_pokemons(
            sorted(pokemons, key=lambda x: x.id)
        )  # Ordenamos la lista por id y la cargamos en la base de datos de equipos


# Funcion que carga las estadisticas de un pokemon
def cargar_estadisticas(pokemon_estadisticas_ruta: str, pokemon_id: int) -> Estadistica:
    with open(
        pokemon_estadisticas_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de estadisticas
        estadisticas_csv = csv.DictReader(f, delimiter=",")
        for (
            estadistica
        ) in (
            estadisticas_csv
        ):  # Recorro el archivo buscando las estadisticas del pokemon
            if estadistica["pokemon_id"] == str(
                pokemon_id
            ):  # Si el id del pokemon coincide
                if estadistica["stat_id"] == str(ATAQUE_ID):
                    ataque_pokemon = estadistica["base_stat"]
                if estadistica["stat_id"] == str(DEFENSA_ID):
                    defensa_pokemon = estadistica["base_stat"]
                if estadistica["stat_id"] == str(ATAQUE_ESPECIAL_ID):
                    ataque_especial_pokemon = estadistica["base_stat"]
                if estadistica["stat_id"] == str(DEFENSA_ESPECIAL_ID):
                    defensa_especial_pokemon = estadistica["base_stat"]
                if estadistica["stat_id"] == str(PUNTOS_DE_GOLPE_ID):
                    puntos_de_golpe_pokemon = estadistica["base_stat"]
                if estadistica["stat_id"] == str(VELOCIDAD_ID):
                    velocidad_pokemon = estadistica["base_stat"]
            else:  # Si no coincide el id del pokemon
                continue
        return Estadistica(
            ataque=ataque_pokemon,  # type: ignore
            defensa=defensa_pokemon,  # type: ignore
            ataque_especial=ataque_especial_pokemon,  # type: ignore
            defensa_especial=defensa_especial_pokemon,  # type: ignore
            puntos_de_golpe=puntos_de_golpe_pokemon,  # type: ignore
            velocidad=velocidad_pokemon,  # type: ignore
        )  # Retorno el objeto Estadistica


# Funcion que busca las id de las evoluciones de un pokemon
def cargar_evoluciones_por_pokemon(
    pokemon_id: int, pokemon_evoluciones_ruta: str
) -> list[int]:
    evoluciones_id = []  # Lista vacia para guardar las id de las evoluciones
    with open(
        pokemon_evoluciones_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de evoluciones
        pokemon_evoluciones_contenido = csv.DictReader(f, delimiter=",")
        for evolucion_por_pokemon in pokemon_evoluciones_contenido:
            if int(evolucion_por_pokemon["id"]) == pokemon_id:
                evoluciones_id.append(int(evolucion_por_pokemon["evolution_id"]))
    return evoluciones_id


# Funcion que carga las evoluciones de un pokemon
def mostrar_evoluciones_por_pokemon(
    evoluciones_id: list[int], pokemon_ruta: str
) -> list[PokemonEvolucion]:
    evoluciones: list[PokemonEvolucion] = []
    with open(pokemon_ruta, encoding="utf-8") as f:  # Abro el archivo de pokemons
        pokemons_contenido_basico = csv.DictReader(f, delimiter=",")
        for pokemon in pokemons_contenido_basico:
            if (
                int(pokemon["id"]) in evoluciones_id
            ):  # Si la id del pokemon esta en la lista de id de evoluciones
                nueva_evolucion: PokemonEvolucion = PokemonEvolucion(
                    id=int(pokemon["id"]),
                    imagen=f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon["id"]}.png",
                    nombre=str(pokemon["identifier"]),
                )  # Creo el objeto PokemonEvolucion
                evoluciones.append(nueva_evolucion)
    return evoluciones


# Funcion que busca las id de los tipos de un pokemon
def cargar_tipos_por_id_Pokemon(pokemon_id: int, pokemon_tipos_ruta: str) -> list[int]:
    tipos_id: list[int] = []  # Lista vacia para guardar las id de los tipos
    with open(
        pokemon_tipos_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de las id de los tipos
        pokemons_tipos_por_id = csv.DictReader(f, delimiter=",")
        for pokemon_tipo_por_id in pokemons_tipos_por_id:
            if int(pokemon_tipo_por_id["pokemon_id"]) == pokemon_id:
                tipos_id.append(int(pokemon_tipo_por_id["type_id"]))
    return tipos_id


# Funcion que busca el nombre de un tipo por su id
def nombre_por_id(id: int, tipo_nombres_ruta: str) -> str | None:
    with open(
        tipo_nombres_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de nombres de tipos
        nombres_tipos_por_id = csv.DictReader(f, delimiter=",")
        for nombre_tipo_por_id in nombres_tipos_por_id:
            if (
                int(nombre_tipo_por_id["type_id"]) == id
                and int(nombre_tipo_por_id["local_language_id"]) == 7
            ):
                return str(nombre_tipo_por_id["name"])


# Funcion que busca las id de las debilidades de un tipo por su id
def debilidades_por_id(id: int, tipos_eficacia_ruta: str) -> list[int]:
    id_debilidades: list[int] = []  # Lista vacia para guardar las id de las debilidades
    with open(
        tipos_eficacia_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de eficacia de tipos
        todas_las_eficacias = csv.DictReader(f, delimiter=",")
        for eficacia in todas_las_eficacias:
            if (
                int(eficacia["target_type_id"]) == id
                and int(eficacia["damage_factor"]) == 200
            ):
                id_debilidades.append(int(eficacia["damage_type_id"]))
    return id_debilidades


# Funcion que carga los tipos y debilidades de un pokemon
def cargar_tipos_y_debilidades(
    pokemon_id: int,
    pokemon_tipos_ruta: str,
    tipo_nombres_ruta: str,
    tipos_eficacia_ruta: str,
) -> list[TipoPokemon]:
    lista_id_tipos = cargar_tipos_por_id_Pokemon(
        pokemon_id, pokemon_tipos_ruta
    )  # Lista de id de los tipos del pokemon
    tipos_pokemon: list[TipoPokemon] = (
        []
    )  # Lista vacia para guardar los tipos del pokemon
    for tipo in lista_id_tipos:
        lista_tipos_nombre = nombre_por_id(tipo, tipo_nombres_ruta)  # Nombre del tipo
        lista_debilidades_id = debilidades_por_id(
            tipo, tipos_eficacia_ruta
        )  # Lista de id de las debilidades del tipo
        debilidades: list[Tipo] = (
            []
        )  # Lista vacia para guardar las debilidades del tipo
        for debilidad_id in lista_debilidades_id:
            nombre_debilidad = nombre_por_id(debilidad_id, tipo_nombres_ruta)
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
    move_damage_class_prose_ruta: str,
    move_effect_prose_ruta: str,
    movimientos_ruta: str,
    movimientos_nombres_ruta: str,
    tipos_nombres_ruta: str,
    pokemon_ruta: str,
    pokemon_movimientos_ruta: str,
):
    movimientos: list[Movimiento] = []  # Creo la lista vacia de tipo Movimiento
    # Cargar movimientos reducidos para reusarlos y no volver a recorrer los archivos
    movimientos_reducidos = lista_movimientos_reducido(
        move_damage_class_prose_ruta,
        move_effect_prose_ruta,
        movimientos_ruta,
        movimientos_nombres_ruta,
        tipos_nombres_ruta,
    )

    pokemons_movimiento = lista_pokemons_movimientos(
        pokemon_ruta
    )  # Lista de pokemons para los movimientos_huevo/nivel/maquina
    with open(
        pokemon_movimientos_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de pokemon_moves
        pokemon_movimientos_csv = csv.DictReader(f, delimiter=",")

        movimiento_indice = (
            {}
        )  # Creo un índice para acceder rápidamente a los pokemons por move_id
        for movimiento in pokemon_movimientos_csv:
            movimiento_id = int(movimiento["move_id"])
            pokemon_id = int(movimiento["pokemon_id"])
            pokemon_movimiento_metodo = int(movimiento["pokemon_move_method_id"])
            version_group_id = int(movimiento["version_group_id"])
            formato = {
                "pokemon_id": pokemon_id,
                "pokemon_move_method_id": pokemon_movimiento_metodo,
                "version_group_id": version_group_id,
            }
            if movimiento_id not in movimiento_indice:
                movimiento_indice[movimiento_id] = []
            movimiento_indice[movimiento_id].append(formato)
        # Cargamos los movimientos en la lista
        for movimiento in movimientos_reducidos:
            # Listas de los pokemons que aprenden el movimiento
            lista_huevo = []
            lista_maquina = []
            lista_nivel = []
            # Conjuntos para evitar duplicados, y en vez de listas, set() para acceder mas rapido
            huevo_ids = set()
            maquina_ids = set()
            nivel_ids = set()
            # Buscamos los pokemons del movimiento en el índice
            if movimiento.id in movimiento_indice:
                for dict in movimiento_indice[movimiento.id]:
                    pokemon_id = dict["pokemon_id"]
                    pokemon_movimiento_metodo = dict["pokemon_move_method_id"]
                    for pokemon in pokemons_movimiento:
                        if pokemon.id == pokemon_id:
                            if (
                                pokemon_movimiento_metodo == 2
                                and pokemon.id not in huevo_ids
                            ):  # Segunda condicion para que no se repitan en la lista
                                lista_huevo.append(pokemon)
                                huevo_ids.add(pokemon.id)
                            if (
                                pokemon_movimiento_metodo == 4
                                and pokemon.id not in maquina_ids
                            ):  # Segunda condicion para que no se repitan en la lista
                                lista_maquina.append(pokemon)
                                maquina_ids.add(pokemon.id)
                            if (
                                pokemon_movimiento_metodo == 1
                                and pokemon.id not in nivel_ids
                            ):  # Segunda condicion para que no se repitan en la lista
                                lista_nivel.append(pokemon)
                                nivel_ids.add(pokemon.id)

            movimientos.append(
                Movimiento(
                    id=movimiento.id,
                    nombre=movimiento.nombre,
                    tipo=movimiento.tipo,
                    categoria=movimiento.categoria,
                    potencia=movimiento.potencia,
                    precision=movimiento.precision,
                    usos=movimiento.usos,
                    efecto=movimiento.efecto,
                    pokemon_por_huevo=lista_huevo,
                    pokemon_por_maquina=lista_maquina,
                    pokemon_por_nivel=lista_nivel,
                )
            )  # Creo el objeto Movimiento y lo appendeo a la lista
        get_database_movimientos().cargar_movimientos(
            sorted(movimientos, key=lambda x: x.id)
        )  # Ordenamos la lista por id y la cargamos en la base de datos de movimientos
        get_database_equipos().cargar_movimientos(
            sorted(movimientos, key=lambda x: x.id)
        )  # Ordenamos la lista por id y la cargamos en la base de datos de equipos


# Funcion que carga los nombres de los movimientos en español
def nombre_movimiento(movimientos_nombres_ruta: str) -> list:
    movimientos = []  # Lista vacia para guardar los nombres de los movimientos
    with open(
        movimientos_nombres_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de nombres de movimientos
        movimientos_nombres_csv = csv.DictReader(f, delimiter=",")

        for movimiento in movimientos_nombres_csv:
            if movimiento["local_language_id"] == str(LENGUAJE_ID):
                movimiento_id = int(movimiento["move_id"])
                movimiento_nombre = movimiento["name"]
                movimientos.append(
                    {"move_id": movimiento_id, "move_name": movimiento_nombre}
                )

        return movimientos


# Funcion que carga los pokemons para los movimientos/huevo/nivel/maquina
def lista_pokemons_movimientos(pokemon_ruta: str) -> list[PokemonMovimiento]:
    pokemons_movimiento: list[PokemonMovimiento] = (
        []
    )  # Creo la lista vacia de tipo PokemonMovimiento
    with open(pokemon_ruta, encoding="utf-8") as f:  # Abro el archivo de pokemons
        pokemons_csv = csv.DictReader(f, delimiter=",")
        # Recorro el archivo y cargo los pokemons en la lista
        for pokemon in pokemons_csv:
            pokemon_id = int(pokemon["id"])
            pokemon_imagen = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
            pokemon_nombre = pokemon["identifier"]
            pokemon_altura = int(pokemon["height"]) / 10
            pokemon_peso = int(pokemon["weight"]) / 10

            pokemons_movimiento.append(
                PokemonMovimiento(
                    id=pokemon_id,
                    nombre=pokemon_nombre,
                    imagen=pokemon_imagen,
                    altura=pokemon_altura,
                    peso=pokemon_peso,
                )
            )  # Creo el objeto PokemonMovimiento y lo appendeo a la lista
        return pokemons_movimiento


# Funcion que carga los movimientos reducidos
def lista_movimientos_reducido(
    move_damage_class_prose_ruta: str,
    move_effect_prose_ruta: str,
    movimientos_ruta: str,
    movimientos_nombres_ruta: str,
    tipos_nombres_ruta: str,
) -> list[MovimientoReducido]:
    movimientos: list[MovimientoReducido] = (
        []
    )  # Creo la lista vacia de tipo MovimientoReducido
    with open(
        movimientos_ruta, encoding="utf-8"
    ) as f1:  # Abro el archivo de movimientos
        movimientos_csv = csv.DictReader(f1, delimiter=",")

        movimientos_nombres = nombre_movimiento(
            movimientos_nombres_ruta
        )  # Lista de nombres de movimientos en español
        tipos = cargar_tipos(tipos_nombres_ruta)  # Lista de tipos
        # Recorro el archivo y cargo los movimientos en la lista
        for movimiento in movimientos_csv:
            movimiento_id = int(movimiento["id"])
            for nombre in movimientos_nombres:
                if nombre["move_id"] == movimiento_id:
                    movimiento_nombre = nombre["move_name"]

            for tipo in tipos:
                if tipo.id == int(movimiento["type_id"]):
                    movimiento_tipo = tipo

            damage_class_id = movimiento["damage_class_id"]

            if movimiento["power"] == "":
                movimiento_poder = 0
            else:
                movimiento_poder = int(movimiento["power"])
            if movimiento["accuracy"] == "":
                movimiento_precision = 0
            else:
                movimiento_precision = int(movimiento["accuracy"])
            if movimiento["pp"] == "":
                movimiento_pp = 0
            else:
                movimiento_pp = int(movimiento["pp"])

            efecto_id = movimiento["effect_id"]

            with open(
                move_damage_class_prose_ruta, encoding="utf-8"
            ) as f1:  # Abro el archivo de categorias de movimientos
                move_damage_class_prose_csv = csv.DictReader(f1, delimiter=",")
                for (
                    damage_class
                ) in (
                    move_damage_class_prose_csv
                ):  # Recorro el archivo buscando la categoria del movimiento
                    if (
                        damage_class["local_language_id"] == str(LENGUAJE_ID)
                        and damage_class["move_damage_class_id"] == damage_class_id
                    ):
                        movimiento_categoria = damage_class["name"]

            with open(
                move_effect_prose_ruta, encoding="utf-8"
            ) as f2:  # Abro el archivo de efectos de movimientos
                move_effect_prose_csv = csv.DictReader(f2, delimiter=",")
                for (
                    efecto
                ) in (
                    move_effect_prose_csv
                ):  # Recorro el archivo buscando el efecto del movimiento
                    if efecto["move_effect_id"] == efecto_id:
                        movimiento_efecto = efecto["short_effect"]

            movimientos.append(
                MovimientoReducido(
                    id=movimiento_id,
                    nombre=movimiento_nombre,
                    tipo=movimiento_tipo,
                    categoria=movimiento_categoria,
                    potencia=movimiento_poder,
                    precision=movimiento_precision,
                    usos=movimiento_pp,
                    efecto=movimiento_efecto,
                )
            )  # Creo el objeto MovimientoReducido y lo appendeo a la lista
    return movimientos


# Funcion que carga los tipos
def cargar_tipos(tipos_nombres_ruta: str) -> list[Tipo]:
    tipos = []  # Lista vacia para guardar los tipos
    with open(
        tipos_nombres_ruta, encoding="utf-8"
    ) as f:  # Abro el archivo de nombres de tipos
        tipos_nombres_csv = csv.DictReader(f, delimiter=",")

        for tipo in tipos_nombres_csv:
            if tipo["local_language_id"] == str(LENGUAJE_ID):
                tipo_id = int(tipo["type_id"])
                tipo_nombre = tipo["name"]
                tipos.append(
                    Tipo(id=tipo_id, nombre=tipo_nombre)
                )  # Creo el objeto Tipo y lo appendeo a la lista
        return tipos
