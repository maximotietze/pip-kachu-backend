from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.error import Error
from models.integrante import AgregarIntegrante, Integrante, EditarIntegrante
from models.pokemon import PokemonReducido
from models.tipo import Tipo
from models.movimiento import AgregarMovimiento, MovimientoReducido
from fastapi import HTTPException, status
from itertools import count
import csv

_id_counter = count(1)


def tomar_efecto_por_effect_id(id_effect: int, move_effect_prose_path: str) -> str:
    with open(move_effect_prose_path, encoding="utf-8") as f:
        all_moves_effects = csv.DictReader(f, delimiter=",")
        for move in all_moves_effects:
            if int(move["move_effect_id"]) == id_effect:
                return move["short_effect"]


def tomar_categoria_por_damage_class_id(
    damage_class_id: int, move_damage_class_prose_path: str
) -> str:
    with open(move_damage_class_prose_path, encoding="utf-8") as f:
        all_damage_classes = csv.DictReader(f, delimiter=",")
        for damage_class in all_damage_classes:
            if (
                int(damage_class["move_damage_class_id"]) == damage_class_id
                and int(damage_class["local_language_id"]) == 7
            ):
                return damage_class["name"]


def nombre_por_pokemon_id(id_pokemon, pokemon_path) -> str | None:
    with open(pokemon_path, encoding="utf-8") as f:
        all_pokemons = csv.DictReader(f, delimiter=",")
        for pokemon in all_pokemons:
            if int(pokemon["id"]) == id_pokemon:
                return pokemon["identifier"]
    return None


def nombre_tipo_por_type_id(type_id, type_names_path: str) -> str:
    with open(type_names_path, encoding="utf-8") as f:
        all_types_names = csv.DictReader(f, delimiter=",")
        for type_name in all_types_names:
            if (
                int(type_name["type_id"]) == type_id
                and int(type_name["local_language_id"]) == 7
            ):
                return type_name["name"]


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


def validar_movimiento(
    id_pokemon, movimiento: AgregarMovimiento, pokemon_moves_path: str
) -> bool:
    with open(pokemon_moves_path, encoding="utf-8") as f:
        all_pokemon_moves = csv.DictReader(f, delimiter=",")
        for pokemon_move in all_pokemon_moves:
            if (
                int(pokemon_move["pokemon_id"]) == id_pokemon
                and int(pokemon_move["move_id"]) == movimiento.id_movimiento
            ):
                return True
    return False


def devolver_informacion_segun_id_movimiento(
    movimiento_id: AgregarMovimiento,
    moves_names_path: str,
    type_names_path: str,
    moves_path: str,
) -> MovimientoReducido:
    # busco el nombre del movimiento en español
    nombre_movimiento: str = ""
    with open(moves_names_path, encoding="utf-8") as f:
        all_moves_names = csv.DictReader(f, delimiter=",")
        for move_name in all_moves_names:
            if (
                int(move_name["move_id"]) == movimiento_id.id_movimiento
                and int(move_name["local_language_id"]) == 7
            ):
                nombre_movimiento: str = move_name["name"]

    with open(moves_path, encoding="utf-8") as f2:
        all_moves = csv.DictReader(f2, delimiter=",")
        for move in all_moves:
            if int(move["id"]) == movimiento_id.id_movimiento:
                movimiento_nuevo: MovimientoReducido = MovimientoReducido(
                    id=movimiento_id.id_movimiento,
                    nombre=nombre_movimiento,
                    tipo=Tipo(
                        id=int(move["type_id"]),
                        nombre=nombre_tipo_por_type_id(
                            int(move["type_id"]), "data/type_names.csv"
                        ),
                    ),
                    categoria=tomar_categoria_por_damage_class_id(
                        int(move["damage_class_id"]), "data/move_damage_class_prose.csv"
                    ),
                    potencia=int(move["power"]) if move["power"] != "" else 0,
                    precision=int(move["accuracy"]) if move["accuracy"] != "" else 0,
                    usos=int(move["pp"]) if move["pp"] != "" else 0,
                    efecto=tomar_efecto_por_effect_id(
                        int(move["effect_id"]), "data/move_effect_prose.csv"
                    ),
                )
                return movimiento_nuevo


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
        if not self.equipos:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No hay equipos registrados en el sistema",
            )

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
        nombre_pokemon = nombre_por_pokemon_id(
            integrante_nuevo.id_pokemon, "data/pokemon.csv"
        )
        if nombre_pokemon == None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"el ID:{integrante_nuevo.id_pokemon} no es valida para un pokemon existente",
            )
        for equipo in self.equipos:
            if equipo.id == id:
                integrante = Integrante(
                    id=len(equipo.integrantes) + 1,
                    apodo=integrante_nuevo.apodo,
                    pokemon=PokemonReducido(
                        id=integrante_nuevo.id_pokemon,
                        nombre=nombre_pokemon,
                        imagen=f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/%7Bintegrante_nuevo.id_pokemon%7D.png",
                        tipos=tomar_todos_tipos_id_pokemon(
                            integrante_nuevo.id_pokemon,
                            "data/type_names.csv",
                            "data/pokemon_types.csv",
                        ),
                    ),
                    movimientos=[],
                )
                if len(equipo.integrantes) < 6:
                    equipo.integrantes.append(integrante)
                    return integrante
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El equipo ya tiene 6 integrantes",
            )

    def agregar_movimiento_integrante(
        self, id_equipo: int, id_integrante: int, movimiento: AgregarMovimiento
    ) -> MovimientoReducido:
        for equipo in self.equipos:
            if equipo.id == id_equipo:
                for integrante in equipo.integrantes:
                    if integrante.id == id_integrante:
                        validar_movimiento_pokemon = validar_movimiento(
                            integrante.id, movimiento, "data/pokemon_moves.csv"
                        )
                        if (
                            validar_movimiento_pokemon
                            and len(integrante.movimientos) < 4
                        ):
                            movimiento_nuevo: MovimientoReducido = (
                                devolver_informacion_segun_id_movimiento(
                                    movimiento,
                                    "data/move_names.csv",
                                    "data/type_names.csv",
                                    "data/moves.csv",
                                )
                            )

                            integrante.movimientos.append(movimiento_nuevo)
                            return movimiento_nuevo
                        if not validar_movimiento_pokemon:
                            raise HTTPException(
                                status_code=status.HTTP_400_BAD_REQUEST,
                                detail=f"El movimiento con id {movimiento.id_movimiento} es invalido para el Pokemon con id {integrante.id}",
                            )
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"No se puede agregar el movimiento. el integrante ya cuenta con 4 movimientos",
                        )
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"ID de intregrante invalido",
                    )
                    # aca lanzaria que el id_integrante es invalido
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el ID del equipo",
            )

    def editar_integrante_equipo(
        self,
        id_equipo: int,
        id_integrante: int,
        nueva_informacion_integrante: EditarIntegrante,
    ) -> Integrante:
        for equipo in self.equipos:
            if equipo.id == id_equipo:
                for integrante in equipo.integrantes:
                    if integrante.id == id_integrante:
                        nuevos_movimientos: list[MovimientoReducido] = []
                        for movimiento_id in nueva_informacion_integrante.movimientos:
                            if len(nueva_informacion_integrante.movimientos) > 4:
                                raise HTTPException(
                                    status_code=status.HTTP_400_BAD_REQUEST,
                                    detail=f"Mas de 4 movimientos ingresados. El máximo es 4.",
                                )
                            movimiento_nuevo = AgregarMovimiento(
                                id_movimiento=movimiento_id
                            )
                            validar_movimiento_pokemon = validar_movimiento(
                                integrante.id,
                                movimiento_nuevo,
                                "data/pokemon_moves.csv",
                            )
                            if validar_movimiento_pokemon:
                                movimiento: MovimientoReducido = (
                                    devolver_informacion_segun_id_movimiento(
                                        movimiento_nuevo,
                                        "data/move_names.csv",
                                        "data/type_names.csv",
                                        "data/moves.csv",
                                    )
                                )
                                nuevos_movimientos.append(movimiento)
                            else:
                                raise HTTPException(
                                    status_code=status.HTTP_400_BAD_REQUEST,
                                    detail=f"Movimiento {movimiento_id} invalido para el id {integrante.id}",
                                )

                        nueva_informacion = Integrante(
                            id=integrante.id,
                            apodo=nueva_informacion_integrante.apodo,
                            pokemon=integrante.pokemon,
                            movimientos=nuevos_movimientos,
                        )
                        return nueva_informacion

    def eliminar_equipo(self, id: int) -> Equipo:
        for equipo in self.equipos:
            if equipo.id == id:
                self.equipos.remove(equipo)
                return equipo
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id} no existe",
        )

    def eliminar_integrante(self, id: int, integrante_id: int) -> Integrante:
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
        )

    def modificar(self, id: int, cambiar_nombre: CrearEquipo) -> Equipo:
        for equipo in self.equipos:
            if id == equipo.id:
                equipo.nombre = cambiar_nombre.nombre
                return equipo

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id} no existe",
        )
