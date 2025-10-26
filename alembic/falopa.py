import os

ruta_repositorio = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
pokemon = os.path.join(ruta_repositorio, "data", "pokemon.csv")

print(ruta_repositorio)
