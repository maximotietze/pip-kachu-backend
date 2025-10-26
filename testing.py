import os
import csv

ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))
tipos_nombres = os.path.join(ruta_repositorio, "data", "type_names.csv")
tipos_eficacia = os.path.join(ruta_repositorio, "data", "type_efficacy.csv")
pokemon_movimientos = os.path.join(ruta_repositorio, "data", "pokemon_moves.csv")
LENGUAJE_ID = 7

pokemon_movimiento_lista = []
no_repetidos = set()
with open(pokemon_movimientos, encoding="utf-8") as f:
    pokemon_movimientos_csv = csv.DictReader(f, delimiter=",")
    for pokemon in pokemon_movimientos_csv:
        if (
            int(pokemon["pokemon_move_method_id"]) == 2
            or int(pokemon["pokemon_move_method_id"]) == 4
            or int(pokemon["pokemon_move_method_id"]) == 1
        ):
            pokemon_id = int(pokemon["pokemon_id"])
            movimiento_id = int(pokemon["move_id"])
            pokemon_movimiento_metodo = int(pokemon["pokemon_move_method_id"])
            version_group_id = int(pokemon["version_group_id"])
            formato = {
                "pokemon_id": pokemon_id,
                "move_id": movimiento_id,
                "method_id": pokemon_movimiento_metodo,
            }
            posible_repetido = (pokemon_id, movimiento_id, pokemon_movimiento_metodo)
            if posible_repetido not in no_repetidos:
                no_repetidos.add(posible_repetido)
                pokemon_movimiento_lista.append(formato)

for movimiento in pokemon_movimiento_lista[:2500]:
    print(movimiento)
