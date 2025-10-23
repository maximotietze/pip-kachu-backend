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
    # Base de datos de equipos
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

    # Funcion que busca un equipo por id y lo muestra
    def mostrar_equipo(self, id_equipo: int) -> EquipoCompleto:
        # Recorro todos los equipos y busco el equipo con el id
        for equipo in self.equipos:
            # Lista vacia de integrantes completos
            integrantes_completos = []
            # Si el id del equipo coincide con el id del equipo buscado
            if equipo.id == id_equipo:
                # Recorro todos los integrantes del equipo
                for integrante in equipo.integrantes:
                    # Recorro todos los pokemons y busco el pokemon del integrante
                    for pokemon in self.pokemons:
                        # Lista vacia de tipos del pokemon
                        pokemon_tipos = []
                        # Si el id del pokemon coincide con el id del pokemon del integrante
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
                    # Creo el integrante completo con su pokemon incluyendo sus estadisticas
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
        # Si no se encuentra el equipo, lanzo una excepcion
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    # Funcion que lista todos los equipos en su version reducida
    def lista_equipos(self) -> list[EquipoReducido]:
        # Lista vacia de todos los equipos en su version reducida
        equipos_reducidos = []
        # Recorro todos los equipos y los agrego a la lista de equipos reducidos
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

    # Funcion que crea un nuevo equipo
    def crear_equipo(self, nombre_equipo: CrearEquipo) -> Equipo:
        # Verifico si el nombre del equipo ya existe
        for equipo in self.equipos:
            # Si el nombre del equipo ya existe, lanzo una excepcion
            if equipo.nombre == nombre_equipo.nombre:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo {nombre_equipo.nombre} ya existe",
                )
        id_equipo = max((equipo.id for equipo in self.equipos), default=0) + 1
        nuevo_equipo = Equipo(id=id_equipo, nombre=nombre_equipo.nombre, integrantes=[])
        self.equipos.append(nuevo_equipo)
        return nuevo_equipo

    # Funcion que actualiza el nombre de un equipo
    def actualizar_equipo(self, id_equipo: int, nombre_equipo: CrearEquipo) -> Equipo:
        # Recorro todos los equipos y busco el equipo con el id
        for equipo in self.equipos:
            # Si el nombre del equipo a agregar ya existe, lanzo una excepcion
            if equipo.nombre == nombre_equipo.nombre and not equipo.id == id_equipo:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo {nombre_equipo.nombre} ya existe",
                )
        for equipo in self.equipos:
            # Si el id del equipo coincide con el id del equipo buscado, actualizo su nombre
            if equipo.id == id_equipo:
                equipo.nombre = nombre_equipo.nombre
                return equipo
        # Si no se encuentra el equipo, lanzo una excepcion
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    # Funcion que elimina un equipo
    def eliminar_equipo(self, id_equipo: int) -> Equipo:
        # Recorro todos los equipos y busco el equipo con el id
        for i, equipo in enumerate(self.equipos):
            # Si el id del equipo coincide con el id del equipo buscado, lo elimino
            if equipo.id == id_equipo:
                equipo_eliminado = self.equipos.pop(i)
                return equipo_eliminado
        # Si no se encuentra el equipo, lanzo una excepcion
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    # Funcion que agrega un integrante a un equipo con su pokemon
    def agregar_integrante(
        self, id_equipo: int, nuevo_integrante: AgregarIntegrante
    ) -> IntegranteReducido:
        # Recorro todos los equipos y busco el equipo con el id
        for equipo in self.equipos:
            # Si el id del equipo coincide con el id del equipo buscado
            if equipo.id == id_equipo:
                # Si el equipo ya tiene 6 integrantes, lanzo una excepcion
                if len(equipo.integrantes) == 6:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"El Equipo con id {id_equipo} ya tiene 6 integrantes",
                    )
                # Lista vacia de pokemons en su version reducida
                pokemons_reducidos = []
                # Recorro todos los pokemons y los agrego a la lista de pokemons reducidos
                for pokemon in self.pokemons:
                    # Creo un pokemon reducido con su id, nombre, imagen y tipos
                    tipos = []
                    for tipo_pokemon in pokemon.tipos:
                        tipo = Tipo(id=tipo_pokemon.id, nombre=tipo_pokemon.nombre)
                        tipos.append(tipo)

                    pokemon_reducido = PokemonReducido(
                        id=pokemon.id,
                        nombre=pokemon.nombre,
                        imagen=pokemon.imagen,
                        tipos=tipos,
                    )
                    pokemons_reducidos.append(pokemon_reducido)
                # Recorro todos los pokemons reducidos y busco el pokemon con el id del pokemon del nuevo integrante
                for pokemon_reducido in pokemons_reducidos:
                    if pokemon_reducido.id == nuevo_integrante.id_pokemon:
                        # Si ya hay integrantes, se le suma 1 al id del integrante nuevo
                        if equipo.integrantes:
                            id_integrante = (equipo.integrantes[-1].id) + 1
                        # Si no hay integrantes
                        else:
                            id_integrante = 1
                        integrante_nuevo: IntegranteReducido = IntegranteReducido(
                            id=id_integrante,
                            apodo=nuevo_integrante.apodo,
                            pokemon=pokemon_reducido,
                            movimientos=[],
                        )
                        equipo.integrantes.append(integrante_nuevo)
                        return integrante_nuevo
                # Si el pokemon no existe, lanzo una excepcion
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"El pokemon con id {nuevo_integrante.id_pokemon} no existe",
                )
        # Si no se encuentra el equipo, lanzo una excepcion
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    # Funcion que agrega un movimiento a un integrante de un equipo
    def agregar_movimiento(
        self,
        id_equipo: int,
        id_integrante: int,
        movimiento_a_agregar: AgregarMovimiento,
    ) -> MovimientoReducido:
        # Verifico si el movimiento a agregar existe
        if movimiento_a_agregar.id_movimiento not in [
            movimiento.id for movimiento in self.movimientos
        ]:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El movimiento con id {movimiento_a_agregar.id_movimiento} no existe",
            )

        # Recorro todos los equipos y busco el equipo con el id
        for equipo in self.equipos:
            # Si el id del equipo coincide con el id del equipo buscado
            if equipo.id == id_equipo:
                # Recorro todos los integrantes del equipo
                for integrante in equipo.integrantes:
                    # Si el id del integrante coincide con el id del integrante buscado
                    if integrante.id == id_integrante:
                        # Si el integrante ya tiene 4 movimientos, lanzo una excepcion
                        if len(integrante.movimientos) == 4:
                            raise HTTPException(
                                status_code=status.HTTP_409_CONFLICT,
                                detail=f"No puedes agregar el movimiento con id {movimiento_a_agregar.id_movimiento} porque has alcanzado el maximo de movimientos por integrante, que es 4.",
                            )
                        for movimiento in integrante.movimientos:
                            if movimiento.id == movimiento_a_agregar.id_movimiento:
                                raise HTTPException(
                                    status_code=status.HTTP_409_CONFLICT,
                                    detail=f"El integrante ya tiene el movimiento con id {movimiento_a_agregar.id_movimiento}",
                                )
                        # Recorro todos los movimientos y busco el movimiento con el id del movimiento a agregar
                        for pokemon in self.pokemons:
                            # Si el pokemon del integrante coincide con el pokemon del movimiento a agregar
                            if pokemon.id == integrante.pokemon.id:
                                # Recorro los movimientos que aprende el pokemon, y si coinciden, los agrego
                                for movimiento in pokemon.movimientos_huevo:
                                    if (
                                        movimiento.id
                                        == movimiento_a_agregar.id_movimiento
                                    ):
                                        integrante.movimientos.append(movimiento)
                                        return movimiento
                                for movimiento in pokemon.movimientos_maquina:
                                    if (
                                        movimiento.id
                                        == movimiento_a_agregar.id_movimiento
                                    ):
                                        integrante.movimientos.append(movimiento)
                                        return movimiento
                                for movimiento in pokemon.movimientos_nivel:
                                    if (
                                        movimiento.id
                                        == movimiento_a_agregar.id_movimiento
                                    ):
                                        integrante.movimientos.append(movimiento)
                                        return movimiento
                        # Si el movimiento no lo aprende, lanzo una excepcion
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail=f"El pokemon {integrante.pokemon.nombre} no aprende el movimiento con id {movimiento_a_agregar.id_movimiento}",
                        )
                # Si no se encuentra el integrante, lanzo una excepcion
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante}",
                )
        # Si no se encuentra el equipo, lanzo una excepcion
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}",
        )

    # Funcion que edita un integrante de un equipo
    def editar_integrante(
        self, id_equipo: int, id_integrante: int, integrante_info: EditarIntegrante
    ) -> IntegranteReducido:
        # Recorro todos los equipos y busco el equipo con el id
        for equipo in self.equipos:
            # Si el id del equipo coincide con el id del equipo buscado
            if equipo.id == id_equipo:
                # Recorro todos los integrantes del equipo
                for integrante in equipo.integrantes:
                    # Si el id del integrante coincide con el id del integrante buscado
                    if integrante.id == id_integrante:
                        lista_movimientos = integrante_info.movimientos
                        # Si se pasa un nuevo apodo, lo actualizo
                        integrante.apodo = integrante_info.apodo
                        # Si la lista de movimientos a agregar tiene mas de 4 elementos
                        if len(lista_movimientos) > 4:
                            raise HTTPException(
                                status_code=status.HTTP_409_CONFLICT,
                                detail=f"Has alcanzado el maximo de movimientos por integrante, que es 4.",
                            )
                        # Lista vacia de movimientos nuevos
                        movimientos_nuevos = []
                        integrante.movimientos = []
                        # Recorro los movimientos que aprende el pokemon, y si coinciden, los agrego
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
                        # Si la cantidad de movimientos nuevos es diferente a la cantidad de movimientos del integrante, lanzo una excepcion
                        if len(movimientos_nuevos) != len(integrante_info.movimientos):
                            raise HTTPException(
                                status_code=status.HTTP_409_CONFLICT,
                                detail=f"Los movimientos que se intentaron agregar no son validos.",
                            )
                        # me fijo que no haya movimientos repetidos
                        return integrante
                # Si no se encuentra el integrante, lanzo una excepcion
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante}",
                )
        # Si no se encuentra el equipo, lanzo una excepcion
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}",
        )

    # Elimina un integrante de un equipo
    def eliminar_integrante(
        self, id_equipo: int, id_integrante: int
    ) -> IntegranteReducido:
        # Recorro todos los equipos y busco el equipo con el id
        for equipo in self.equipos:
            # Si el id del equipo coincide con el id del equipo buscado
            if equipo.id == id_equipo:
                # Recorro todos los integrantes del equipo
                for integrante in equipo.integrantes:
                    # Si el id del integrante coincide con el id del integrante buscado, lo eliminamos
                    if integrante.id == id_integrante:
                        equipo.integrantes.remove(integrante)
                        return integrante
                # Si no se encuentra el integrante, lanzo una excepcion
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante}",
                )
        # Si no se encuentra el equipo, lanzo una excepcion
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}",
        )
