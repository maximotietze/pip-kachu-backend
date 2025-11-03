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
    # Funcion que busca un equipo por id y lo muestra
    def mostrar_equipo(self, id_equipo: int, session: SessionDep) -> EquipoCompleto:
        query_equipo = (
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
        # Equipo buscado con sus relaciones
        equipo = session.exec(query_equipo).first()
        if equipo:
            lista_integrantes: list[Integrante] = []
            for integrante in equipo.integrantes:
                lista_tipos: list[Tipo] = []
                for tipo in integrante.pokemon.tipos:
                    lista_tipos.append(
                        Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre)
                    )
                if tipo.tipo_2:
                    lista_tipos.append(
                        Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre)
                    )

                lista_movimientos: list[MovimientoReducido] = []
                for movimiento in integrante.movimientos:
                    lista_movimientos.append(
                        MovimientoReducido(
                            id=movimiento.id,
                            nombre=movimiento.nombre,
                            tipo=Tipo(
                                id=movimiento.tipo.id, nombre=movimiento.tipo.nombre
                            ),
                            categoria=movimiento.categoria,
                            potencia=movimiento.potencia,
                            precision=movimiento.precision,
                            usos=movimiento.usos,
                            efecto=movimiento.efecto,
                        )
                    )
                lista_integrantes.append(
                    Integrante(
                        id=integrante.id,
                        apodo=integrante.apodo,
                        pokemon=PokemonIntegrante(
                            id=integrante.pokemon.id,
                            imagen=integrante.pokemon.imagen,
                            nombre=integrante.pokemon.nombre,
                            estadisticas=Estadistica(
                                ataque=integrante.pokemon.estadisticas.ataque,
                                defensa=integrante.pokemon.estadisticas.defensa,
                                ataque_especial=integrante.pokemon.estadisticas.ataque_especial,
                                defensa_especial=integrante.pokemon.estadisticas.defensa_especial,
                                puntos_de_golpe=integrante.pokemon.estadisticas.puntos_de_golpe,
                                velocidad=integrante.pokemon.estadisticas.velocidad,
                            ),
                            tipos=lista_tipos,
                        ),
                        movimientos=lista_movimientos,
                    )
                )
            return EquipoCompleto(
                id=equipo.equipo_id,
                nombre=equipo.nombre,
                integrantes=lista_integrantes,
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe",
        )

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
        # Buscamos un equipo con el mismo nombre (y distinta id) para evitar duplicados
        query_nombre_equipo_existente = select(EquipoTabla).where(
            EquipoTabla.nombre == nombre_equipo.nombre
        )
        nombre_del_equipo_existente = session.exec(
            query_nombre_equipo_existente
        ).first()
        query_id_equipo_existente = select(EquipoTabla).where(
            EquipoTabla.equipo_id == id_equipo
        )
        id_equipo_existente = session.exec(query_id_equipo_existente).first()
        if id_equipo_existente:
            if (
                nombre_del_equipo_existente
                and nombre_del_equipo_existente.equipo_id != id_equipo
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo con nombre {nombre_equipo.nombre} ya existe",
                )
            # Actualizo el nombre del equipo
            query_actualizar_nombre_equipo = (
                update(EquipoTabla)
                .where(EquipoTabla.equipo_id == id_equipo)  # type: ignore
                .values(nombre=nombre_equipo.nombre)
            )
            session.exec(query_actualizar_nombre_equipo)
            session.commit()

            # Buscamos el equipo actualizado para retornarlo
            query_consulta_equipo = (
                select(EquipoTabla)
                .options(
                    selectinload(EquipoTabla.integrantes).options(  # type: ignore
                        selectinload(IntegranteTabla.pokemon).selectinload(  # type: ignore
                            PokemonTabla.tipos  # type: ignore
                        ),  # tipos del Pokémon
                        selectinload(IntegranteTabla.movimientos).selectinload(  # type: ignore
                            MovimientoTabla.tipo  # type: ignore
                        ),  # tipo del movimiento
                    )
                )
                .where(EquipoTabla.equipo_id == id_equipo)
            )
            # Equipo actualizado con sus relaciones
            equipo = session.exec(query_consulta_equipo).first()
            listado_integrantes: list[Integrante] = []
            if equipo:
                for integrante in equipo.integrantes:
                    lista_tipos = []
                    for tipo in integrante.pokemon.tipos:
                        lista_tipos.append(
                            Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre)
                        )
                    if tipo.tipo_2:
                        lista_tipos.append(
                            Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre)
                        )

                    listado_movimientos = []
                    for movimiento in integrante.movimientos:
                        listado_movimientos.append(
                            MovimientoReducido(
                                id=movimiento.id,
                                nombre=movimiento.nombre,
                                tipo=Tipo(
                                    id=movimiento.tipo.id, nombre=movimiento.tipo.nombre
                                ),
                                categoria=movimiento.categoria,
                                potencia=movimiento.potencia,
                                precision=movimiento.precision,
                                usos=movimiento.usos,
                                efecto=movimiento.efecto,
                            )
                        )

                    listado_integrantes.append(
                        Integrante(
                            id=integrante.id,
                            apodo=integrante.apodo,
                            pokemon=PokemonIntegrante(
                                id=integrante.pokemon.id,
                                imagen=integrante.pokemon.imagen,
                                nombre=integrante.pokemon.nombre,
                                estadisticas=Estadistica(
                                    ataque=integrante.pokemon.estadisticas.ataque,
                                    defensa=integrante.pokemon.estadisticas.defensa,
                                    ataque_especial=integrante.pokemon.estadisticas.ataque_especial,
                                    defensa_especial=integrante.pokemon.estadisticas.defensa_especial,
                                    puntos_de_golpe=integrante.pokemon.estadisticas.puntos_de_golpe,
                                    velocidad=integrante.pokemon.estadisticas.velocidad,
                                ),
                                tipos=lista_tipos,
                            ),
                            movimientos=listado_movimientos,
                        )
                    )
                return EquipoCompleto(
                    id=equipo.equipo_id,
                    nombre=equipo.nombre,
                    integrantes=listado_integrantes,
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    # Funcion que elimina un equipo
    def eliminar_equipo(self, id_equipo: int, session: SessionDep) -> EquipoCompleto:
        # Buscamos que exista el equipo
        query_id_equipo = select(EquipoTabla).where(EquipoTabla.equipo_id == id_equipo)
        id_equipo_existente = session.exec(query_id_equipo).first()
        if id_equipo_existente:
            query_consulta_equipo = (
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
            # Equipo a eliminar con sus relaciones (lo buscamos para retornarlo)
            equipo = session.exec(query_consulta_equipo).first()
            listado_integrantes: list[Integrante] = []
            if equipo:
                for integrante in equipo.integrantes:
                    lista_tipos = []
                    for tipo in integrante.pokemon.tipos:
                        lista_tipos.append(
                            Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre)
                        )
                    if tipo.tipo_2:
                        lista_tipos.append(
                            Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre)
                        )

                    listado_movimientos = []
                    for movimiento in integrante.movimientos:
                        listado_movimientos.append(
                            MovimientoReducido(
                                id=movimiento.id,
                                nombre=movimiento.nombre,
                                tipo=Tipo(
                                    id=movimiento.tipo.id, nombre=movimiento.tipo.nombre
                                ),
                                categoria=movimiento.categoria,
                                potencia=movimiento.potencia,
                                precision=movimiento.precision,
                                usos=movimiento.usos,
                                efecto=movimiento.efecto,
                            )
                        )

                    listado_integrantes.append(
                        Integrante(
                            id=integrante.id,
                            apodo=integrante.apodo,
                            pokemon=PokemonIntegrante(
                                id=integrante.pokemon.id,
                                imagen=integrante.pokemon.imagen,
                                nombre=integrante.pokemon.nombre,
                                estadisticas=Estadistica(
                                    ataque=integrante.pokemon.estadisticas.ataque,
                                    defensa=integrante.pokemon.estadisticas.defensa,
                                    ataque_especial=integrante.pokemon.estadisticas.ataque_especial,
                                    defensa_especial=integrante.pokemon.estadisticas.defensa_especial,
                                    puntos_de_golpe=integrante.pokemon.estadisticas.puntos_de_golpe,
                                    velocidad=integrante.pokemon.estadisticas.velocidad,
                                ),
                                tipos=lista_tipos,
                            ),
                            movimientos=listado_movimientos,
                        )
                    )
                # Eliminamos el equipo y sus integrantes
                query_equipo_eliminado = delete(EquipoTabla).where(EquipoTabla.equipo_id == id_equipo)  # type: ignore
                query_integrantes_eliminados = delete(IntegranteTabla).where(IntegranteTabla.equipo_id == id_equipo)  # type: ignore
                session.exec(query_equipo_eliminado)
                session.exec(query_integrantes_eliminados)
                session.commit()
                return EquipoCompleto(
                    id=equipo.equipo_id,
                    nombre=equipo.nombre,
                    integrantes=listado_integrantes,
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe",
        )

    # Funcion que agrega un integrante a un equipo con su pokemon
    def agregar_integrante(
        self, id_equipo: int, nuevo_integrante: AgregarIntegrante, session: SessionDep
    ) -> IntegranteReducido:
        query_equipo = select(EquipoTabla).options(selectinload(EquipoTabla.integrantes)).where(EquipoTabla.equipo_id == id_equipo)  # type: ignore
        # Equipo buscado con sus relaciones, para añadirle un integrante nuevo
        equipo = session.exec(query_equipo).first()
        if equipo:
            # Validaciones
            if len(equipo.integrantes) == 6:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"El equipo con id {id_equipo} ya tiene 6 integrantes.",
                )

            # Valido que el pokemon del integrante exista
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
            # Pokemon del integrante
            pokemon = session.exec(query_pokemon).first()
            if pokemon:
                lista_tipos: list[Tipo] = []
                for tipo in pokemon.pokemon.tipos:
                    lista_tipos.append(
                        Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre)
                    )
                    if tipo.tipo_2:
                        lista_tipos.append(
                            Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre)
                        )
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
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe.",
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
        # Equipo buscado con sus relaciones
        equipo = session.exec(query_equipo).first()
        if equipo:
            query_integrante = select(IntegranteTabla).where(
                (IntegranteTabla.equipo_id == id_equipo)
                & (IntegranteTabla.id == id_integrante_equipo)
            )
            # Integrante buscado con sus relaciones
            integrante = session.exec(query_integrante).first()
            if integrante is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante_equipo}.",
                )

            # Validaciones sobre el movimiento a agregar (si existe, si el pokemon lo aprende, si ya lo tiene asignado, si no supera el maximo de movimientos)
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

            query_consulta_cantidad_movimientos = select(
                IntegranteMovimientoTabla
            ).where(IntegranteMovimientoTabla.id_integrante == id_integrante_equipo)
            cantidad_movimientos = session.exec(
                query_consulta_cantidad_movimientos
            ).all()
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
                return MovimientoReducido(
                    id=movimiento_informacion.id,
                    nombre=movimiento_informacion.nombre,
                    tipo=Tipo(
                        id=movimiento_informacion.tipo.id,
                        nombre=movimiento_informacion.tipo.nombre,
                    ),
                    categoria=movimiento_informacion.categoria,
                    potencia=movimiento_informacion.potencia,
                    precision=movimiento_informacion.precision,
                    usos=movimiento_informacion.usos,
                    efecto=movimiento_informacion.efecto,
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El equipo con id {id_equipo} no existe.",
        )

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
        # Equipo buscado con sus relaciones para editar un integrante
        if equipo:
            # Validaciones del integrante a editar (existencia, apodo unico, movimientos validos, pokemon que aprende los movimientos, maximo de movimientos)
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
                    detail=f"Has alcanzado el maximo de movimientos por integrante, que es 4.",
                )

            if len(integrante_info.movimientos) != len(
                set(integrante_info.movimientos)
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"No se han podido agregar los movimientos. Hay movimientos repetidos en la lista.",
                )

            for movimiento in integrante_info.movimientos:
                query_movimiento_a_aprender = select(PokemonMovimientoTabla).where(
                    (PokemonMovimientoTabla.move_id == movimiento)
                    & (
                        PokemonMovimientoTabla.pokemon_id
                        == integrante_existente.pokemon_id
                    )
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
                movimiento_a_aprender = session.exec(
                    query_movimiento_a_aprender
                ).first()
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
                lista_tipos: list[Tipo] = []
                for tipo in integrante.pokemon.tipos:
                    lista_tipos.append(
                        Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre)
                    )
                if tipo.tipo_2:
                    lista_tipos.append(
                        Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre)
                    )

                listado_movimientos: list[MovimientoReducido] = []
                for movimiento in integrante.movimientos:
                    listado_movimientos.append(
                        MovimientoReducido(
                            id=movimiento.id,
                            nombre=movimiento.nombre,
                            tipo=Tipo(
                                id=movimiento.tipo.id, nombre=movimiento.tipo.nombre
                            ),
                            categoria=movimiento.categoria,
                            potencia=movimiento.potencia,
                            precision=movimiento.precision,
                            usos=movimiento.usos,
                            efecto=movimiento.efecto,
                        )
                    )
                return Integrante(
                    id=integrante.id,
                    apodo=integrante.apodo,
                    pokemon=PokemonIntegrante(
                        id=integrante.pokemon.id,
                        imagen=integrante.pokemon.imagen,
                        nombre=integrante.pokemon.nombre,
                        estadisticas=Estadistica(
                            ataque=integrante.pokemon.estadisticas.ataque,
                            defensa=integrante.pokemon.estadisticas.defensa,
                            ataque_especial=integrante.pokemon.estadisticas.ataque_especial,
                            defensa_especial=integrante.pokemon.estadisticas.defensa_especial,
                            puntos_de_golpe=integrante.pokemon.estadisticas.puntos_de_golpe,
                            velocidad=integrante.pokemon.estadisticas.velocidad,
                        ),
                        tipos=lista_tipos,
                    ),
                    movimientos=listado_movimientos,
                )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}.",
        )

    # Funcion que elimina un integrante de un equipo
    def eliminar_integrante(
        self, id_equipo: int, id_integrante: int, session: SessionDep
    ) -> IntegranteReducido:
        query_equipo = select(EquipoTabla).where(EquipoTabla.equipo_id == id_equipo)
        equipo = session.exec(query_equipo).first()
        if equipo:
            query_integrante = select(IntegranteTabla).where(
                (IntegranteTabla.equipo_id == id_equipo)
                & (IntegranteTabla.id == id_integrante)
            )
            # Obtengo el integrante a eliminar con sus relaciones para eliminarlo y devolver su informacion
            integrante = session.exec(query_integrante).first()
            if integrante is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No existe el integrante con id {id_integrante}.",
                )

            lista_tipos: list[Tipo] = []
            for tipo in integrante.pokemon.tipos:
                lista_tipos.append(Tipo(id=tipo.tipo_1.id, nombre=tipo.tipo_1.nombre))
                if tipo.tipo_2:
                    lista_tipos.append(
                        Tipo(id=tipo.tipo_2.id, nombre=tipo.tipo_2.nombre)
                    )

            lista_movimientos: list[MovimientoReducido] = []
            for movimiento in integrante.movimientos:
                lista_movimientos.append(
                    MovimientoReducido(
                        id=movimiento.id,
                        nombre=movimiento.nombre,
                        tipo=Tipo(
                            id=movimiento.tipo.id,
                            nombre=movimiento.tipo.nombre,
                        ),
                        categoria=movimiento.categoria,
                        potencia=movimiento.potencia,
                        precision=movimiento.precision,
                        usos=movimiento.usos,
                        efecto=movimiento.efecto,
                    )
                )
            # Elimino el integrante de la base de datos
            query_eliminar_integrante = delete(IntegranteTabla).where(
                (IntegranteTabla.equipo_id == id_equipo)  # type: ignore
                & (IntegranteTabla.id == id_integrante)
            )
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
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe el equipo con id {id_equipo}.",
        )
