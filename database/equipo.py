from models.equipo import Equipo, EquipoReducido, EquipoCompleto, CrearEquipo
from models.pokemon import Pokemon, PokemonReducido, PokemonIntegrante
from models.movimiento import Movimiento, AgregarMovimiento, MovimientoReducido
from models.integrante import (
    Integrante,
    IntegranteReducido,
    AgregarIntegrante,
    EditarIntegrante,
)
from models.tipo import Tipo
from fastapi import HTTPException, status


class DBEquipos:
    def __init__(self):
        self.equipos = []
        self.pokemons = []
        self.movimientos = []

    def cargar_equipos(self, equipos: list[Equipo]) -> None:
        self.equipos = equipos

    def cargar_pokemons(self, pokemons: list[Pokemon]) -> None:
        self.pokemons = pokemons

    def cargar_movimientos(self, movimientos: list[Movimiento]) -> None:
        self.movimientos = movimientos

    # endpoint de mostrar equipo completto
    def mostrar_equipo(self, id_equipo: int) -> EquipoCompleto:
        for equipo in self.equipos:
            integrantes_completos = []
            if equipo.id == id_equipo:
                for integrante in equipo.integrantes:
                    for pokemon in self.pokemons:
                        pokemon_tipos = []
                        if integrante.pokemon.id == pokemon.id:
                            for tipo in pokemon.tipos:
                                pokemon_tipos.append(
                                    Tipo(id=tipo.id, nombre=tipo.nombre)
                                )
                            pokemon_integrante = PokemonIntegrante(
                                id=pokemon.id,
                                imagen=pokemon.imagen,
                                nombre=pokemon.nombre,
                                estadisticas=pokemon.estadisticas,
                                tipos=pokemon_tipos,
                            )
                    integrante_completo = Integrante(
                        id=integrante.id,
                        apodo=integrante.apodo,
                        pokemon=pokemon_integrante,
                        movimientos=integrante.movimientos,
                    )
                    integrantes_completos.append(integrante_completo)
                return EquipoCompleto(
                    id=equipo.id,
                    nombre=equipo.nombre,
                    integrantes=integrantes_completos,
                )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El equipo con id {id_equipo} no existe",
        )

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

    def crear_equipo(self, nombre_equipo: CrearEquipo) -> Equipo:
        for equipo in self.equipos:
            if equipo.nombre == nombre_equipo.nombre:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo {nombre_equipo} ya existe",
                )
        id_equipo = max((equipo.id for equipo in self.equipos), default=0) + 1
        nuevo_equipo = Equipo(id=id_equipo, nombre=nombre_equipo.nombre, integrantes=[])
        self.equipos.append(nuevo_equipo)
        return Equipo(id=id_equipo, nombre=nombre_equipo.nombre, integrantes=[])

    def actualizar_equipo(self, id_equipo: int, nombre_equipo: CrearEquipo) -> Equipo:
        for equipo in self.equipos:
            if equipo.id == id_equipo:
                equipo.nombre = nombre_equipo.nombre
                return equipo
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    def eliminar_equipo(self, id_equipo: int) -> Equipo:
        for i, equipo in enumerate(self.equipos):
            if equipo.id == id_equipo:
                equipo_eliminado = self.equipos.pop(i)
                return equipo_eliminado
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    def agregar_integrante(
        self, id_equipo: int, integrante_nuevo: AgregarIntegrante
    ) -> Integrante:
        pokemons_reducidos = []

        for pokemon in self.pokemons:
            tipos = []
            for tipo_pokemon in pokemon.tipos:
                tipo = Tipo(id=tipo_pokemon.id, nombre=tipo_pokemon.nombre)
                tipos.append(tipo)

            pokemon_reducido = PokemonReducido(
                id=pokemon.id, nombre=pokemon.nombre, imagen=pokemon.imagen, tipos=tipos
            )
            pokemons_reducidos.append(pokemon_reducido)

        for equipo in self.equipos:
            if equipo.id == id_equipo:
                if len(equipo.integrantes) == 6:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"El Equipo con id {id_equipo} ya tiene 6 integrantes",
                    )
                for pokemon_reducido in pokemons_reducidos:
                    if pokemon_reducido.id == integrante_nuevo.id_pokemon:
                        if equipo.integrantes:  # si hay integrantes
                            id_integrante = (equipo.integrantes[-1].id) + 1
                        else:  # si la lista está vacía
                            id_integrante = 1
                        integrante_nuevo: IntegranteReducido = IntegranteReducido(
                            id=id_integrante,
                            apodo=integrante_nuevo.apodo,
                            pokemon=pokemon_reducido,
                            movimientos=[],
                        )
                        equipo.integrantes.append(integrante_nuevo)
                        return integrante_nuevo
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El pokemon con id {integrante_nuevo.id_pokemon} no existe",
                )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    def agregar_movimiento(
        self, id_equipo: int, id_integrante: int, movimiento: AgregarMovimiento
    ) -> MovimientoReducido:
        for equipo in self.equipos:
            if equipo.id == id_equipo:
                for integrante in equipo.integrantes:
                    if integrante.id == id_integrante:
                        if len(integrante.movimientos) == 4:
                            raise HTTPException(
                                status_code=status.HTTP_409_CONFLICT,
                                detail=f"No se pueden agregar movimientos. Maximo alcanzado",
                            )
                        for pokemon in self.pokemons:
                            if pokemon.id == integrante.pokemon.id:
                                for movimiento1 in pokemon.movimientos_huevo:
                                    if movimiento1.id == movimiento.id_movimiento:
                                        integrante.movimientos.append(movimiento1)
                                        return movimiento1
                                for movimiento2 in pokemon.movimientos_maquina:
                                    if movimiento2.id == movimiento.id_movimiento:
                                        integrante.movimientos.append(movimiento2)
                                        return movimiento2
                                for movimiento3 in pokemon.movimientos_nivel:
                                    if movimiento3.id == movimiento.id_movimiento:
                                        integrante.movimientos.append(movimiento3)
                                        return movimiento3
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"Movimiento invalido",
                        )
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante}",
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}",
        )

    def editar_integrante(
        self, id_equipo: int, id_integrante: int, integrante_info: EditarIntegrante
    ) -> IntegranteReducido:
        for equipo in self.equipos:
            if equipo.id == id_equipo:
                for integrante in equipo.integrantes:
                    if integrante.id == id_integrante:
                        lista_movimientos = integrante_info.movimientos
                        if len(lista_movimientos) > 4:
                            raise HTTPException(
                                status_code=status.HTTP_409_CONFLICT,
                                detail=f"Demasiados movimientos. El maximo de movimientos por integrante es 4.",
                            )
                        movimientos_nuevos = []
                        integrante.movimientos = []
                        for pokemon in self.pokemons:
                            if pokemon.id == integrante.pokemon.id:
                                for movimiento in pokemon.movimientos_huevo:
                                    if movimiento.id in lista_movimientos:
                                        movimientos_nuevos.append(movimiento)
                                for movimiento in pokemon.movimientos_maquina:
                                    if movimiento.id in lista_movimientos:
                                        movimientos_nuevos.append(movimiento)
                                for movimiento in pokemon.movimientos_nivel:
                                    if movimiento.id in lista_movimientos:
                                        movimientos_nuevos.append(movimiento)
                        integrante.movimientos = movimientos_nuevos
                        ids_encontrados = [m.id for m in movimientos_nuevos]
                        if set(lista_movimientos) != set(ids_encontrados):
                            raise HTTPException(
                                status_code=status.HTTP_404_NOT_FOUND,
                                detail=f" movimientos  invalidos para el Pokémon asociado al integrante. ",
                            )
                        # me fijo que no haya movimientos repetidos
                        return integrante
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante}",
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}",
        )

    def eliminar_integrante(
        self, id_equipo: int, id_integrante: int
    ) -> IntegranteReducido:
        for equipo in self.equipos:
            if equipo.id == id_equipo:
                for integrante in equipo.integrantes:
                    if integrante.id == id_integrante:
                        equipo.integrantes.remove(integrante)
                        return integrante
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante}",
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}",
        )
