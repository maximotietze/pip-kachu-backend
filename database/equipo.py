from models.equipo import Equipo, EquipoReducido, EquipoCompleto, CrearEquipo
from models.pokemon import PokemonReducido, PokemonIntegrante
from models.movimiento import AgregarMovimiento, MovimientoReducido
from models.integrante import (
    Integrante,
    IntegranteReducido,
    AgregarIntegrante,
    EditarIntegrante,
)
from models.tipo import Tipo
from models.tablas import (
    Equipo as EquipoTabla,
    Integrante as IntegranteTabla,
    Pokemon as PokemonTabla,
    PokemonMovimiento as PokemonMovimientoTabla,
    IntegranteMovimiento as IntegranteMovimientoTabla,
    Movimiento as MovimientoTabla,
)
from models.estadisticas import Estadistica

from sqlalchemy.orm import selectinload
from sqlmodel import insert, select, delete, update

from dependencies.sqlmodel import SessionDep

from fastapi import HTTPException, status


class DBEquipos:
    # Funciones auxiliares para reutilizar código

    def construir_lista_tipos(self, pokemon_tipos) -> list[Tipo]:
        # Construye una lista de Tipo a partir de las relaciones de tipos de un pokemon
        lista_tipos: list[Tipo] = []
        for tipo in pokemon_tipos:
            lista_tipos.append(Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre))
            if tipo.tipo_2:
                lista_tipos.append(Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre))
        return lista_tipos

    def construir_movimiento_reducido(
        self, movimiento_tabla: MovimientoTabla
    ) -> MovimientoReducido:
        # Construye un MovimientoReducido a partir de un MovimientoTabla
        return MovimientoReducido(
            id=movimiento_tabla.id,
            nombre=movimiento_tabla.nombre,
            tipo=Tipo(
                id=movimiento_tabla.tipo.id,
                nombre=movimiento_tabla.tipo.nombre,
            ),
            categoria=movimiento_tabla.categoria,
            potencia=movimiento_tabla.potencia,
            precision=movimiento_tabla.precision,
            usos=movimiento_tabla.usos,
            efecto=movimiento_tabla.efecto,
        )

    def construir_lista_movimientos(self, movimientos) -> list[MovimientoReducido]:
        # Construye una lista de MovimientoReducido
        return [self.construir_movimiento_reducido(mov) for mov in movimientos]

    def construir_integrante(self, integrante_tabla: IntegranteTabla) -> Integrante:
        # Construye un Integrante completo a partir de IntegranteTabla
        lista_tipos = self.construir_lista_tipos(integrante_tabla.pokemon.tipos)
        lista_movimientos = self.construir_lista_movimientos(
            integrante_tabla.movimientos
        )

        return Integrante(
            id=integrante_tabla.id,
            apodo=integrante_tabla.apodo,
            pokemon=PokemonIntegrante(
                id=integrante_tabla.pokemon.id,
                imagen=integrante_tabla.pokemon.imagen,
                nombre=integrante_tabla.pokemon.nombre,
                estadisticas=Estadistica(
                    ataque=integrante_tabla.pokemon.estadisticas.ataque,
                    defensa=integrante_tabla.pokemon.estadisticas.defensa,
                    ataque_especial=integrante_tabla.pokemon.estadisticas.ataque_especial,
                    defensa_especial=integrante_tabla.pokemon.estadisticas.defensa_especial,
                    puntos_de_golpe=integrante_tabla.pokemon.estadisticas.puntos_de_golpe,
                    velocidad=integrante_tabla.pokemon.estadisticas.velocidad,
                ),
                tipos=lista_tipos,
            ),
            movimientos=lista_movimientos,
        )

    def construir_equipo_completo(self, equipo_tabla: EquipoTabla) -> EquipoCompleto:
        # Construye un EquipoCompleto a partir de EquipoTabla con sus integrantes
        lista_integrantes = [
            self.construir_integrante(integrante)
            for integrante in equipo_tabla.integrantes
        ]
        return EquipoCompleto(
            id=equipo_tabla.equipo_id,
            nombre=equipo_tabla.nombre,
            integrantes=lista_integrantes,
        )

    def obtener_equipo_con_relaciones(
        self, id_equipo: int, session: SessionDep
    ) -> EquipoTabla:
        # Obtiene un equipo con todas sus relaciones cargadas
        query = (
            select(EquipoTabla)
            .options(
                selectinload(EquipoTabla.integrantes).options(  # type: ignore
                    selectinload(IntegranteTabla.pokemon).selectinload(  # type: ignore
                        PokemonTabla.tipos  # type: ignore
                    ),
                    selectinload(IntegranteTabla.movimientos).selectinload(  # type: ignore
                        MovimientoTabla.tipo  # type: ignore
                    ),
                )
            )
            .where(EquipoTabla.equipo_id == id_equipo)
        )
        equipo = session.exec(query).first()
        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El equipo con id {id_equipo} no existe",
            )
        return equipo

    # Funcion que busca un equipo por id y lo muestra
    def mostrar_equipo(self, id_equipo: int, session: SessionDep) -> EquipoCompleto:
        equipo = self.obtener_equipo_con_relaciones(id_equipo, session)
        return self.construir_equipo_completo(equipo)

    # Funcion que lista todos los equipos en su version reducida
    def lista_equipos(self, session: SessionDep) -> list[EquipoReducido]:
        query_equipos = select(EquipoTabla).options(selectinload(EquipoTabla.integrantes))  # type: ignore
        # Lista de equipos con sus relaciones
        equipos = session.exec(query_equipos).all()
        equipos_reducidos: list[EquipoReducido] = []
        for equipo in equipos:
            equipos_reducidos.append(
                EquipoReducido(
                    id=equipo.equipo_id,
                    nombre=equipo.nombre,
                    cantidad_integrantes=len(equipo.integrantes),
                )
            )
        return equipos_reducidos

    # Funcion que crea un nuevo equipo
    def crear_equipo(
        self,
        nombre_equipo: CrearEquipo,
        session: SessionDep,
    ) -> Equipo:
        query_equipo_existente = select(EquipoTabla).where(
            EquipoTabla.nombre == nombre_equipo.nombre
        )
        equipo_existente = session.exec(query_equipo_existente).first()
        if equipo_existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El equipo {nombre_equipo.nombre} ya existe",
            )
        nuevo_equipo = EquipoTabla(nombre=nombre_equipo.nombre)  # type: ignore
        session.add(nuevo_equipo)
        session.commit()
        session.refresh(nuevo_equipo)
        return Equipo(
            id=nuevo_equipo.equipo_id,
            nombre=nuevo_equipo.nombre,
            integrantes=[],
        )

    # Funcion que actualiza el nombre de un equipo
    def actualizar_equipo(
        self, id_equipo: int, nombre_equipo: CrearEquipo, session: SessionDep
    ) -> EquipoCompleto:
        # Buscar equipo a actualizar
        equipo = self.obtener_equipo_con_relaciones(id_equipo, session)

        # Validar que no exista otro equipo con el mismo nombre
        query_nombre_duplicado = select(EquipoTabla).where(
            (EquipoTabla.nombre == nombre_equipo.nombre)
            & (EquipoTabla.equipo_id != id_equipo)
        )
        equipo_nombre_duplicado = session.exec(query_nombre_duplicado).first()
        if equipo_nombre_duplicado:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El equipo con nombre {nombre_equipo.nombre} ya existe",
            )

        equipo.nombre = nombre_equipo.nombre
        session.add(equipo)
        session.commit()
        session.refresh(equipo)

        return self.construir_equipo_completo(equipo)

    # Funcion que elimina un equipo
    def eliminar_equipo(self, id_equipo: int, session: SessionDep) -> EquipoCompleto:
        # Buscamos el equipo a eliminar
        equipo = self.obtener_equipo_con_relaciones(id_equipo, session)

        equipo_completo = self.construir_equipo_completo(equipo)

        # Eliminar el equipo y sus integrantes
        query_equipo_eliminado = delete(EquipoTabla).where(EquipoTabla.equipo_id == id_equipo)  # type: ignore
        query_integrantes_eliminados = delete(IntegranteTabla).where(IntegranteTabla.equipo_id == id_equipo)  # type: ignore
        session.exec(query_equipo_eliminado)
        session.exec(query_integrantes_eliminados)
        session.commit()

        return equipo_completo

    # Funcion que agrega un integrante a un equipo con su pokemon
    def agregar_integrante(
        self, id_equipo: int, nuevo_integrante: AgregarIntegrante, session: SessionDep
    ) -> IntegranteReducido:
        query_equipo = select(EquipoTabla).options(selectinload(EquipoTabla.integrantes)).where(EquipoTabla.equipo_id == id_equipo)  # type: ignore
        equipo = session.exec(query_equipo).first()

        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El equipo con id {id_equipo} no existe.",
            )

        if len(equipo.integrantes) == 6:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El equipo con id {id_equipo} ya tiene 6 integrantes.",
            )

        query_pokemon_existente = select(PokemonTabla).where(
            PokemonTabla.id == nuevo_integrante.id_pokemon
        )
        pokemon_existente = session.exec(query_pokemon_existente).first()
        if pokemon_existente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe el pokemon con id {nuevo_integrante.id_pokemon}.",
            )

        for integrante in equipo.integrantes:
            if integrante.apodo == nuevo_integrante.apodo:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo con id {id_equipo} ya tiene un integrante con apodo {integrante.apodo}.",
                )

        # Agrego el nuevo integrante a la database
        nuevo_integrante_informacion = IntegranteTabla(apodo=nuevo_integrante.apodo, pokemon_id=nuevo_integrante.id_pokemon, equipo_id=id_equipo)  # type: ignore
        session.add(nuevo_integrante_informacion)
        session.commit()
        session.refresh(nuevo_integrante_informacion)

        # Obtengo la informacion del integrante agregado para devolverla
        query_pokemon = (
            select(IntegranteTabla)
            .options(
                selectinload(IntegranteTabla.pokemon).selectinload(  # type: ignore
                    PokemonTabla.tipos  # type: ignore
                ),
                selectinload(IntegranteTabla.pokemon).selectinload(  # type: ignore
                    PokemonTabla.estadisticas  # type: ignore
                ),
            )
            .where(
                (IntegranteTabla.equipo_id == id_equipo)
                & (IntegranteTabla.apodo == nuevo_integrante.apodo)
            )
        )
        pokemon = session.exec(query_pokemon).first()
        if pokemon:
            lista_tipos = self.construir_lista_tipos(pokemon.pokemon.tipos)
            return IntegranteReducido(
                id=nuevo_integrante_informacion.id,
                apodo=nuevo_integrante.apodo,
                pokemon=PokemonReducido(
                    id=nuevo_integrante_informacion.pokemon_id,
                    imagen=pokemon.pokemon.imagen,
                    nombre=pokemon.pokemon.nombre,
                    tipos=lista_tipos,
                ),
                movimientos=[],
            )

    # Funcion que agrega un movimiento a un integrante de un equipo
    def agregar_movimiento(
        self,
        id_equipo: int,
        id_integrante_equipo: int,
        movimiento_a_agregar: AgregarMovimiento,
        session: SessionDep,
    ) -> MovimientoReducido:
        query_equipo = select(EquipoTabla).where(EquipoTabla.equipo_id == id_equipo)
        equipo = session.exec(query_equipo).first()

        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El equipo con id {id_equipo} no existe.",
            )

        query_integrante = select(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)
            & (IntegranteTabla.id == id_integrante_equipo)
        )
        integrante = session.exec(query_integrante).first()

        if integrante is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe el integrante con id {id_integrante_equipo}.",
            )

        query_movimientos = select(MovimientoTabla).where(
            MovimientoTabla.id == movimiento_a_agregar.id_movimiento
        )
        movimiento_existente = session.exec(query_movimientos).first()
        if movimiento_existente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe el movimiento con id {movimiento_a_agregar.id_movimiento}.",
            )

        query_movimiento = select(PokemonMovimientoTabla).where(
            (PokemonMovimientoTabla.move_id == movimiento_a_agregar.id_movimiento)
            & (PokemonMovimientoTabla.pokemon_id == integrante.pokemon_id)
        )
        movimiento_a_aprender = session.exec(query_movimiento).first()
        if movimiento_a_aprender is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El pokemon con id {integrante.pokemon_id} no aprende el movimiento con id {movimiento_a_agregar.id_movimiento}.",
            )

        query_movimiento_ya_agregado = select(IntegranteMovimientoTabla).where(
            (IntegranteMovimientoTabla.id_integrante == id_integrante_equipo)
            & (
                IntegranteMovimientoTabla.id_movimiento
                == movimiento_a_agregar.id_movimiento
            )
        )
        movimiento_ya_agregado = session.exec(query_movimiento_ya_agregado).first()
        if movimiento_ya_agregado:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El integrante con id {id_integrante_equipo} ya tiene el movimiento con id {movimiento_a_agregar.id_movimiento} asignado.",
            )

        query_consulta_cantidad_movimientos = select(IntegranteMovimientoTabla).where(
            IntegranteMovimientoTabla.id_integrante == id_integrante_equipo
        )
        cantidad_movimientos = session.exec(query_consulta_cantidad_movimientos).all()
        if len(cantidad_movimientos) == 4:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"No puedes agregar el movimiento con id {movimiento_a_agregar.id_movimiento} porque has alcanzado el maximo de movimientos por integrante, que es 4",
            )

        # Si todas las validaciones pasaron, agrego el movimiento al integrante
        nuevo_movimiento = IntegranteMovimientoTabla(
            id_integrante=id_integrante_equipo,
            id_movimiento=movimiento_a_aprender.move_id,
        )
        session.add(nuevo_movimiento)
        session.commit()

        # Obtengo la informacion del movimiento agregado para devolverla
        movimiento_informacion = session.exec(
            select(MovimientoTabla)
            .options(selectinload(MovimientoTabla.tipo))  # type: ignore
            .where(MovimientoTabla.id == nuevo_movimiento.id_movimiento)
        ).first()
        if movimiento_informacion:
            return self.construir_movimiento_reducido(movimiento_informacion)

    # Funcion que edita un integrante de un equipo
    def editar_integrante(
        self,
        id_equipo: int,
        id_integrante: int,
        integrante_info: EditarIntegrante,
        session: SessionDep,
    ) -> Integrante:
        query_equipo = select(EquipoTabla).where(EquipoTabla.equipo_id == id_equipo)
        equipo = session.exec(query_equipo).first()

        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe el equipo con id {id_equipo}.",
            )

        query_integrante_existente = select(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)
            & (IntegranteTabla.id == id_integrante)
        )
        integrante_existente = session.exec(query_integrante_existente).first()
        if integrante_existente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El integrante con id {id_integrante} no existe en el equipo con id {id_equipo}.",
            )

        query_apodo_integrante = select(IntegranteTabla.apodo).where(
            (IntegranteTabla.id == id_integrante)
            & (IntegranteTabla.equipo_id == id_equipo)
        )
        apodo_integrante = session.exec(query_apodo_integrante).first()
        if apodo_integrante == integrante_info.apodo:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"No se le puede añadir el apodo al integrante con id {id_integrante} porque ya lo ocupa otro integrante del equipo.",
            )

        if len(integrante_info.movimientos) > 4:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Has alcanzado el maximo de movimientos por integrante, que es 4.",
            )

        if len(integrante_info.movimientos) != len(set(integrante_info.movimientos)):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No se han podido agregar los movimientos. Hay movimientos repetidos en la lista.",
            )

        # Validar cada movimiento
        for movimiento in integrante_info.movimientos:
            query_movimiento_a_aprender = select(PokemonMovimientoTabla).where(
                (PokemonMovimientoTabla.move_id == movimiento)
                & (PokemonMovimientoTabla.pokemon_id == integrante_existente.pokemon_id)
            )
            query_movimiento_existente = select(MovimientoTabla).where(
                MovimientoTabla.id == movimiento
            )
            movimiento_existente = session.exec(query_movimiento_existente).first()
            if movimiento_existente is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"El movimiento con id {movimiento} no existe.",
                )
            movimiento_a_aprender = session.exec(query_movimiento_a_aprender).first()
            if movimiento_a_aprender is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"El pokemon con id {integrante_existente.pokemon_id} no aprende el movimiento con id {movimiento}.",
                )

        # Superadas las validaciones, procedemos a eliminar los movimientos del integrante para editarlos
        query_eliminar_movimientos_viejos = delete(IntegranteMovimientoTabla).where(IntegranteMovimientoTabla.id_integrante == id_integrante)  # type: ignore
        session.exec(query_eliminar_movimientos_viejos)
        session.commit()

        # Movimientos a ingresar al integrante
        valores = [
            {"id_integrante": id_integrante, "id_movimiento": movimiento}
            for movimiento in integrante_info.movimientos
        ]

        query_insertar = insert(IntegranteMovimientoTabla).values(valores)
        session.exec(query_insertar)
        session.commit()

        # Actualizacion del nombre del integrante
        query_actualizar_nombre_integrante = (
            update(IntegranteTabla)
            .where(
                (IntegranteTabla.equipo_id == id_equipo)  # type: ignore
                & (IntegranteTabla.id == id_integrante)  # type: ignore
            )
            .values(apodo=integrante_info.apodo)
        )
        session.exec(query_actualizar_nombre_integrante)
        session.commit()

        # Obtengo la informacion del integrante editado para devolverla
        query_integrante = (
            select(IntegranteTabla)
            .options(
                selectinload(IntegranteTabla.pokemon).options(  # type: ignore
                    selectinload(PokemonTabla.tipos)  # type: ignore
                ),
                selectinload(IntegranteTabla.movimientos).options(  # type: ignore
                    selectinload(MovimientoTabla.tipo)  # type: ignore
                ),
            )
            .where(
                (IntegranteTabla.equipo_id == id_equipo)
                & (IntegranteTabla.id == id_integrante)
            )
        )
        integrante = session.exec(query_integrante).first()
        if integrante:
            return self.construir_integrante(integrante)

    # Funcion que elimina un integrante de un equipo
    def eliminar_integrante(
        self, id_equipo: int, id_integrante: int, session: SessionDep
    ) -> IntegranteReducido:
        query_equipo = select(EquipoTabla).where(EquipoTabla.equipo_id == id_equipo)
        equipo = session.exec(query_equipo).first()

        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe el equipo con id {id_equipo}.",
            )

        query_integrante = select(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)
            & (IntegranteTabla.id == id_integrante)
        )
        integrante = session.exec(query_integrante).first()

        if integrante is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No existe el integrante con id {id_integrante}.",
            )

        lista_tipos = self.construir_lista_tipos(integrante.pokemon.tipos)
        lista_movimientos = self.construir_lista_movimientos(integrante.movimientos)

        # Elimino el integrante de la base de datos
        query_eliminar_integrante = delete(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)  # type: ignore
            & (IntegranteTabla.id == id_integrante)
        )
        query_eliminar_movimientos_integrante = delete(IntegranteMovimientoTabla).where(
            IntegranteMovimientoTabla.id_integrante == id_integrante  # type: ignore
        )
        session.exec(query_eliminar_movimientos_integrante)
        session.exec(query_eliminar_integrante)
        session.commit()

        return IntegranteReducido(
            id=integrante.id,
            apodo=integrante.apodo,
            pokemon=PokemonReducido(
                id=integrante.pokemon.id,
                nombre=integrante.pokemon.nombre,
                imagen=integrante.pokemon.imagen,
                tipos=lista_tipos,
            ),
            movimientos=lista_movimientos,
        )
