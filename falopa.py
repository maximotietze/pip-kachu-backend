import csv, os

ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "."))
pokemon_tipos = os.path.join(ruta_repositorio, "data", "pokemon_types.csv")


with open(pokemon_tipos, encoding="utf-8") as f:
    pokemon_tipos_csv = csv.DictReader(f, delimiter=",")
    pokemon_indice = {}
    for linea in pokemon_tipos_csv:
        pokemon_id = int(linea["pokemon_id"])
        formato = {
            "tipo_id": int(linea["type_id"]),
        }
        if pokemon_id not in pokemon_indice:
            pokemon_indice[pokemon_id] = []
        pokemon_indice[pokemon_id].append(formato)

pokemon_lista = []
for pokemon in pokemon_indice:
    try:
        formato = {
            "pokemon_id": pokemon,
            "tipo_id_1": pokemon_indice[pokemon][0]["tipo_id"],
            "tipo_id_2": pokemon_indice[pokemon][1]["tipo_id"],
        }
    except:
        formato = {
            "pokemon_id": pokemon,
            "tipo_id_1": pokemon_indice[pokemon][0]["tipo_id"],
            "tipo_id_2": None,
        }
    pokemon_lista.append(formato)

for pokemon in pokemon_lista:
    print(pokemon)
