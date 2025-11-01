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
from dependencies.sqlmodel import SessionDep
from fastapi import HTTPException, status
from sqlmodel import insert, select, delete, update
from models.tablas import (
    Equipo as EquipoTabla,
    Integrante as IntegranteTabla,
    Pokemon as PokemonTabla,
    PokemonMovimiento,
    IntegranteMovimiento,
    Movimiento as MovimientoTabla,
)
from models.estadisticas import Estadistica
from sqlalchemy.orm import selectinload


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
    def mostrar_equipo(self, id_equipo: int, session: SessionDep) -> EquipoCompleto:
        # me fijo si existe el id_equipo pasado por parametro (aprovecho y ya me traigo los integrantes)
        query_consulta_equipo = (
            select(EquipoTabla)
            .options(
                selectinload(EquipoTabla.integrantes).options(
                    selectinload(IntegranteTabla.pokemon).selectinload(
                        PokemonTabla.tipos
                    ),  # tipos del Pokémon
                    selectinload(IntegranteTabla.movimientos).selectinload(
                        MovimientoTabla.tipo
                    ),  # tipo del movimiento
                )
            )
            .where(EquipoTabla.equipo_id == id_equipo)
        )
        equipo = session.exec(query_consulta_equipo).first()
        # si no existe el equipo con id_equipo entonces lanzo el error
        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el equipo con id {id_equipo}",
            )

        listado_integrantes: list[Integrante] = []
        for integrante in equipo.integrantes:
            # cargo los tipos del pokemon asociado al integrante
            lista_tipos = []
            for tipo in integrante.pokemon.tipos:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_1.tipo_id, nombre=tipo.tipo_1.nombre)
                )
            if tipo.tipo_2:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_2.tipo_id, nombre=tipo.tipo_2.nombre)
                )
            # cargos los movimientos asociados al integrante
            listado_movimientos = []
            for movimiento in integrante.movimientos:
                listado_movimientos.append(
                    MovimientoReducido(
                        id=movimiento.move_id,
                        nombre=movimiento.nombre,
                        tipo=Tipo(
                            id=movimiento.tipo.tipo_id, nombre=movimiento.tipo.nombre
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
                        id=integrante.pokemon.pokemon_id,
                        imagen=integrante.pokemon.pokemon_imagen,
                        nombre=integrante.pokemon.pokemon_nombre,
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
            id=equipo.equipo_id, nombre=equipo.nombre, integrantes=listado_integrantes
        )

    # Funcion que lista todos los equipos en su version reducida
    def lista_equipos(self, session: SessionDep) -> list[EquipoReducido]:
        query = select(EquipoTabla).options(selectinload(EquipoTabla.integrantes))
        equipos = session.exec(query).all()
        print(equipos)
        informacion_equipos: list[EquipoReducido] = []
        for equipo in equipos:
            print(equipo.integrantes)
            informacion_equipos.append(
                EquipoReducido(
                    id=equipo.equipo_id,
                    nombre=equipo.nombre,
                    cantidad_integrantes=len(equipo.integrantes),
                )
            )
        return informacion_equipos

    # Funcion que crea un nuevo equipo
    def crear_equipo(
        self,
        nombre_equipo: CrearEquipo,
        session: SessionDep,
    ) -> Equipo:
        # verificar que no hay un equipo con el mismo nombre
        query_consulta_equipo = select(EquipoTabla).where(
            EquipoTabla.nombre == nombre_equipo.nombre
        )
        resultado_consulta_equipo = session.exec(query_consulta_equipo).first()
        if resultado_consulta_equipo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un equipo con el nombre '{nombre_equipo.nombre}'",
            )
        nuevo_equipo = EquipoTabla(nombre=nombre_equipo.nombre)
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
    ) -> Equipo:
        # me fijo que el nuevo nombre que se le va a poner al equipo, no lo este usando otro equipo existente
        query_consulta_nombre_equipo = select(EquipoTabla).where(
            EquipoTabla.nombre == nombre_equipo.nombre
        )
        nombre_del_equipo = session.exec(query_consulta_nombre_equipo).first()
        if nombre_del_equipo != None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El equipo con nombre {nombre_equipo.nombre} ya existe",
            )
        # me fijo que el id_equipo pasado sea valido
        query_consulta_id_equipo = select(EquipoTabla).where(
            EquipoTabla.equipo_id == id_equipo
        )
        resultado_consulta_id_equipo = session.exec(query_consulta_id_equipo).first()
        if resultado_consulta_id_equipo is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el equipo con id {id_equipo}.",
            )
        # si todo es valido, entonces actualizo el nombre del equipo
        query_actualizar_nombre_equipo = (
            update(EquipoTabla)
            .where(EquipoTabla.equipo_id == id_equipo)
            .values(nombre=nombre_equipo.nombre)
        )
        session.exec(query_actualizar_nombre_equipo)
        session.commit()

        # devuelvo la informacion del equipo

        # consulto a la db la informacion del equipo para poder convertirla a formato json y poder devolver la informacion
        query_consulta_equipo = (
            select(EquipoTabla)
            .options(
                selectinload(EquipoTabla.integrantes).options(
                    selectinload(IntegranteTabla.pokemon).selectinload(
                        PokemonTabla.tipos
                    ),  # tipos del Pokémon
                    selectinload(IntegranteTabla.movimientos).selectinload(
                        MovimientoTabla.tipo
                    ),  # tipo del movimiento
                )
            )
            .where(EquipoTabla.equipo_id == id_equipo)
        )
        equipo = session.exec(query_consulta_equipo).first()
        listado_integrantes: list[Integrante] = []
        for integrante in equipo.integrantes:
            # cargo los tipos del pokemon asociado al integrante
            lista_tipos = []
            for tipo in integrante.pokemon.tipos:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_1.tipo_id, nombre=tipo.tipo_1.nombre)
                )
            if tipo.tipo_2:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_2.tipo_id, nombre=tipo.tipo_2.nombre)
                )
            # cargos los movimientos asociados al integrante
            listado_movimientos = []
            for movimiento in integrante.movimientos:
                listado_movimientos.append(
                    MovimientoReducido(
                        id=movimiento.move_id,
                        nombre=movimiento.nombre,
                        tipo=Tipo(
                            id=movimiento.tipo.tipo_id, nombre=movimiento.tipo.nombre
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
                        id=integrante.pokemon.pokemon_id,
                        imagen=integrante.pokemon.pokemon_imagen,
                        nombre=integrante.pokemon.pokemon_nombre,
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
            id=equipo.equipo_id, nombre=equipo.nombre, integrantes=listado_integrantes
        )

    # Funcion que elimina un equipo
    def eliminar_equipo(self, id_equipo: int, session: SessionDep) -> Equipo:
        # me fijo que el id_equipo sea valido
        query_consulta_id_equipo = select(EquipoTabla).where(
            EquipoTabla.equipo_id == id_equipo
        )
        resultado_consulta_id_equipo = session.exec(query_consulta_id_equipo).first()
        if resultado_consulta_id_equipo is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el equipo con id {id_equipo}.",
            )
        # elimino el equipo pero primero me traigo la informacion del equipo para poder convertirla a formato json y poder devolverla
        query_consulta_equipo = (
            select(EquipoTabla)
            .options(
                selectinload(EquipoTabla.integrantes).options(
                    selectinload(IntegranteTabla.pokemon).selectinload(
                        PokemonTabla.tipos
                    ),  # tipos del Pokémon
                    selectinload(IntegranteTabla.movimientos).selectinload(
                        MovimientoTabla.tipo
                    ),  # tipo del movimiento
                )
            )
            .where(EquipoTabla.equipo_id == id_equipo)
        )
        equipo = session.exec(query_consulta_equipo).first()
        listado_integrantes: list[Integrante] = []
        for integrante in equipo.integrantes:
            # cargo los tipos del pokemon asociado al integrante
            lista_tipos = []
            for tipo in integrante.pokemon.tipos:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_1.tipo_id, nombre=tipo.tipo_1.nombre)
                )
            if tipo.tipo_2:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_2.tipo_id, nombre=tipo.tipo_2.nombre)
                )
            # cargos los movimientos asociados al integrante
            listado_movimientos = []
            for movimiento in integrante.movimientos:
                listado_movimientos.append(
                    MovimientoReducido(
                        id=movimiento.move_id,
                        nombre=movimiento.nombre,
                        tipo=Tipo(
                            id=movimiento.tipo.tipo_id, nombre=movimiento.tipo.nombre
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
                        id=integrante.pokemon.pokemon_id,
                        imagen=integrante.pokemon.pokemon_imagen,
                        nombre=integrante.pokemon.pokemon_nombre,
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
        # elimino el equipo de la base de datos
        query_equipo_eliminado = delete(EquipoTabla).where(
            EquipoTabla.equipo_id == id_equipo
        )
        session.exec(query_equipo_eliminado)
        session.commit()
        return EquipoCompleto(
            id=equipo.equipo_id, nombre=equipo.nombre, integrantes=listado_integrantes
        )

    # Funcion que agrega un integrante a un equipo con su pokemon
    def agregar_integrante(
        self, id_equipo: int, nuevo_integrante: AgregarIntegrante, session: SessionDep
    ) -> IntegranteReducido:
        # primero consulto cuantos integrantes hay en el equipo
        query_consulta_integrantes_equipo = (
            select(EquipoTabla)
            .options(selectinload(EquipoTabla.integrantes))
            .where(EquipoTabla.equipo_id == id_equipo)
        )
        # consulto si el pokemon_id pasado es valido
        query_validar_pokemon_id = select(PokemonTabla).where(
            PokemonTabla.pokemon_id == nuevo_integrante.id_pokemon
        )
        resultado_validar_pokemon_id = session.exec(query_validar_pokemon_id).first()
        if resultado_validar_pokemon_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el pokemon con id {nuevo_integrante.id_pokemon}.",
            )
        # validaciones para ver si el equipo con id_equipo ya hay 6 integrantes o ya existe un integrante con ese nombre
        equipo = session.exec(query_consulta_integrantes_equipo).first()
        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el equipo con id {id_equipo}.",
            )
        if len(equipo.integrantes) >= 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No se pueden añadir mas integrantes, número máximo de integrantes alcanzado.",
            )
        for integrante in equipo.integrantes:
            if integrante.apodo == nuevo_integrante.apodo:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Ya existe un integrante en el equipo con apodo {integrante.apodo}",
                )

        nuevo_integrante_informacion = IntegranteTabla(
            apodo=nuevo_integrante.apodo,
            pokemon_id=nuevo_integrante.id_pokemon,
            equipo_id=id_equipo,
        )
        session.add(nuevo_integrante_informacion)
        session.commit()
        session.refresh(nuevo_integrante_informacion)

        # devuelvo la informacion en formato IntegranteReducido. Para eso primero tengo que hacer las conversiones y las llamadas a la db
        query_mostrar_info_pokemon = (
            select(IntegranteTabla)
            .options(
                selectinload(IntegranteTabla.pokemon).selectinload(PokemonTabla.tipos),
                selectinload(IntegranteTabla.pokemon).selectinload(
                    PokemonTabla.estadisticas
                ),
            )
            .where(
                (IntegranteTabla.equipo_id == id_equipo)
                & (IntegranteTabla.apodo == nuevo_integrante.apodo)
            )
        )

        resultado_pokemon = session.exec(query_mostrar_info_pokemon).first()

        lista_tipos = []
        for tipo in resultado_pokemon.pokemon.tipos:
            lista_tipos.append(Tipo(id=tipo.tipo_1.tipo_id, nombre=tipo.tipo_1.nombre))
            if tipo.tipo_2:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_2.tipo_id, nombre=tipo.tipo_2.nombre)
                )
        return IntegranteReducido(
            id=nuevo_integrante_informacion.id,
            apodo=nuevo_integrante.apodo,
            pokemon=PokemonReducido(
                id=nuevo_integrante_informacion.pokemon_id,
                imagen=resultado_pokemon.pokemon.pokemon_imagen,
                nombre=resultado_pokemon.pokemon.pokemon_nombre,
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
        # consulto que el equipo sea valido
        query_consulta_integrantes_equipo = select(EquipoTabla).where(
            EquipoTabla.equipo_id == id_equipo
        )
        equipo = session.exec(query_consulta_integrantes_equipo).first()
        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el equipo con id {id_equipo}.",
            )
        # consulto que el integrante exista
        query_consulta_integrante = select(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)
            & (IntegranteTabla.id == id_integrante_equipo)
        )
        integrante = session.exec(query_consulta_integrante).first()
        if integrante is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el integrante con id {id_integrante_equipo}.",
            )
        id_pokemon_integrante = integrante.pokemon_id

        # consulto que el integrante no tenga mas de 4 movimientos
        query_consulta_cantidad_movimientos = select(IntegranteMovimiento).where(
            IntegranteMovimiento.id_integrante == id_integrante_equipo
        )
        cantidad_movimientos = session.exec(query_consulta_cantidad_movimientos).all()
        if len(cantidad_movimientos) == 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No se pueden añadir mas movimiento al integrante con id {id_integrante_equipo} porque ya tiene los maximos permitidos (4).",
            )

        # consulto que el movimiento sea valido (que el pokemon tenga asociado ese movimiento)
        query_consulta_movimiento = select(PokemonMovimiento).where(
            (PokemonMovimiento.move_id == movimiento_a_agregar.id_movimiento)
            & (PokemonMovimiento.pokemon_id == id_pokemon_integrante)
        )
        movimiento = session.exec(query_consulta_movimiento).first()
        if movimiento is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el movimiento {movimiento_a_agregar.id_movimiento} asociado al pokemon con id {id_pokemon_integrante}.",
            )

        # consulto si el integrante ya tiene el movimiento que se le quiere agregar

        query_consulta_movimiento_ya_agregado = select(IntegranteMovimiento).where(
            (IntegranteMovimiento.id_integrante == id_integrante_equipo)
            & (IntegranteMovimiento.id_movimiento == movimiento_a_agregar.id_movimiento)
        )
        ya_tiene_movimiento = session.exec(
            query_consulta_movimiento_ya_agregado
        ).first()
        if ya_tiene_movimiento != None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El integrante con id {id_integrante_equipo} ya tiene el movimiento con id {movimiento_a_agregar.id_movimiento} asignado.",
            )

        # si el movimiento es valido se lo inserto al integrante
        nuevo_movimiento = IntegranteMovimiento(
            id_integrante=id_integrante_equipo, id_movimiento=movimiento.move_id
        )
        session.add(nuevo_movimiento)
        session.commit()
        # me traigo la informacion del movimiento para convertirla en un model que se pueda devolver en formato json
        movimiento_informacion = session.exec(
            select(MovimientoTabla)
            .options(selectinload(MovimientoTabla.tipo))
            .where(MovimientoTabla.move_id == nuevo_movimiento.id_movimiento)
        ).first()

        return MovimientoReducido(
            id=movimiento_informacion.move_id,
            nombre=movimiento_informacion.nombre,
            tipo=Tipo(
                id=movimiento_informacion.tipo.tipo_id,
                nombre=movimiento_informacion.tipo.nombre,
            ),
            categoria=movimiento_informacion.categoria,
            potencia=movimiento_informacion.potencia,
            precision=movimiento_informacion.precision,
            usos=movimiento_informacion.usos,
            efecto=movimiento_informacion.efecto,
        )

    # Funcion que edita un integrante de un equipo
    def editar_integrante(
        self,
        id_equipo: int,
        id_integrante: int,
        integrante_info: EditarIntegrante,
        session: SessionDep,
    ) -> IntegranteReducido:
        # me fijo si existe el id_equipo solicitado
        query_consulta_id_equipo = select(EquipoTabla).where(
            EquipoTabla.equipo_id == id_equipo
        )
        resultado_consulta_id_equipo = session.exec(query_consulta_id_equipo).first()
        if resultado_consulta_id_equipo is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el equipo con id {id_equipo}.",
            )

        # me fijo que exista el id_integrante con el id_equipo solicitado
        query_consulta_id_integrante = select(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)
            & (IntegranteTabla.id == id_integrante)
        )
        resultado_consulta_id_integrante = session.exec(
            query_consulta_id_integrante
        ).first()
        if resultado_consulta_id_integrante is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el integrante con id {id_integrante} en el equipo con id {id_equipo}",
            )
        # me fijo que el nuevo apodo que se le quiere insertar a id_integrante, no lo tenga otro en el mismo equipo
        query_consulta_apodo_integrante = select(IntegranteTabla.apodo).where(
            (IntegranteTabla.id == id_integrante)
            & (IntegranteTabla.equipo_id == id_equipo)
        )
        apodo_integrante = session.exec(query_consulta_apodo_integrante).first()
        if apodo_integrante == integrante_info.apodo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No se le puede añadir el apodo al integrante con id {id_integrante} porque ya lo ocupa otro integrante del equipo.",
            )

        # me fijo que la lista de movimientos no sea mayor a 4 y que no haya movimientos repetidos
        if len(integrante_info.movimientos) > 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Demasiados movimientos para 1 integrante. El maximo son 4",
            )
        if len(integrante_info.movimientos) != len(set(integrante_info.movimientos)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"hay movimientos repetidos en la lista",
            )

        # valido que cada uno de los movimientos pasados sea valido para el pokemon que tiene asignado el integrante
        for movimiento in integrante_info.movimientos:
            query_consulta_movimiento = select(PokemonMovimiento).where(
                (PokemonMovimiento.move_id == movimiento)
                & (
                    PokemonMovimiento.pokemon_id
                    == resultado_consulta_id_integrante.pokemon_id
                )
            )
            movimiento_informacion = session.exec(query_consulta_movimiento).first()
            if movimiento_informacion is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"No existe el movimiento {movimiento} asociado al pokemon con id {resultado_consulta_id_integrante.pokemon_id}.",
                )

        # si todas las validaciones dieron bien, entonces hago lo siguiente:

        # primero elimino los movimientos que tenia asignado el integrante desde antes para luego poder cargar los nuevos

        query_eliminar_movimientos_viejos = delete(IntegranteMovimiento).where(
            IntegranteMovimiento.id_integrante == id_integrante
        )
        session.exec(query_eliminar_movimientos_viejos)
        session.commit()

        # cargo los nuevos movimientos y los inserto
        valores = [
            {"id_integrante": id_integrante, "id_movimiento": movimiento}
            for movimiento in integrante_info.movimientos
        ]

        query_insertar = insert(IntegranteMovimiento).values(valores)
        session.exec(query_insertar)
        session.commit()

        # actualizo el nombre del integrante
        query_actualizar_nombre_integrante = (
            update(IntegranteTabla)
            .where(
                (IntegranteTabla.equipo_id == id_equipo)
                & (IntegranteTabla.id == id_integrante)
            )
            .values(apodo=integrante_info.apodo)
        )
        session.exec(query_actualizar_nombre_integrante)
        session.commit()

        # despues de agregarlos, devuelvo la info del integrante
        query_consulta_integrante = (
            select(IntegranteTabla)
            .options(
                selectinload(IntegranteTabla.pokemon).options(
                    selectinload(PokemonTabla.tipos)  # tipos del Pokémon
                ),
                selectinload(IntegranteTabla.movimientos).options(
                    selectinload(MovimientoTabla.tipo)  # tipo del movimiento
                ),
            )
            .where(
                (IntegranteTabla.equipo_id == id_equipo)
                & (IntegranteTabla.id == id_integrante)
            )
        )
        integrante = session.exec(query_consulta_integrante).first()
        lista_tipos = []
        for tipo in integrante.pokemon.tipos:
            lista_tipos.append(Tipo(id=tipo.tipo_1.tipo_id, nombre=tipo.tipo_1.nombre))
        if tipo.tipo_2:
            lista_tipos.append(Tipo(id=tipo.tipo_2.tipo_id, nombre=tipo.tipo_2.nombre))
        # cargos los movimientos asociados al integrante
        listado_movimientos = []
        for movimiento in integrante.movimientos:
            listado_movimientos.append(
                MovimientoReducido(
                    id=movimiento.move_id,
                    nombre=movimiento.nombre,
                    tipo=Tipo(
                        id=movimiento.tipo.tipo_id, nombre=movimiento.tipo.nombre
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
                id=integrante.pokemon.pokemon_id,
                imagen=integrante.pokemon.pokemon_imagen,
                nombre=integrante.pokemon.pokemon_nombre,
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

    # Elimina un integrante de un equipo
    def eliminar_integrante(
        self, id_equipo: int, id_integrante: int, session: SessionDep
    ) -> IntegranteReducido:
        # me fijo si el id_equipo es valido
        query_consulta_integrantes_equipo = select(EquipoTabla).where(
            EquipoTabla.equipo_id == id_equipo
        )
        equipo = session.exec(query_consulta_integrantes_equipo).first()
        if equipo is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el equipo con id {id_equipo}.",
            )

        # me fijo que el id_integrante exista en el id_equipo
        query_consulta_integrante = select(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)
            & (IntegranteTabla.id == id_integrante)
        )
        integrante = session.exec(query_consulta_integrante).first()
        if integrante is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No existe el integrante con id {id_integrante}.",
            )

        # armo el IntegranteReducido para poder devolverlo en formato json
        lista_tipos: list[Tipo] = []
        for tipo in integrante.pokemon.tipos:
            lista_tipos.append(Tipo(id=tipo.tipo_1.tipo_id, nombre=tipo.tipo_1.nombre))
            if tipo.tipo_2:
                lista_tipos.append(
                    Tipo(id=tipo.tipo_2.tipo_id, nombre=tipo.tipo_2.nombre)
                )

        lista_movimientos: list[MovimientoReducido] = []
        for movimiento in integrante.movimientos:
            lista_movimientos.append(
                MovimientoReducido(
                    id=movimiento.move_id,
                    nombre=movimiento.nombre,
                    tipo=Tipo(
                        id=movimiento.tipo.tipo_id,
                        nombre=movimiento.tipo.nombre,
                    ),
                    categoria=movimiento.categoria,
                    potencia=movimiento.potencia,
                    precision=movimiento.precision,
                    usos=movimiento.usos,
                    efecto=movimiento.efecto,
                )
            )
        # una vez que ya cargue todos los datos con las relaciones que necesitaba para devolver el integranteReducido, ahora si lo elimino de la db.
        query_eliminar_integrente = delete(IntegranteTabla).where(
            (IntegranteTabla.equipo_id == id_equipo)
            & (IntegranteTabla.id == id_integrante)
        )
        session.exec(query_eliminar_integrente)
        session.commit()
        # devuelvo el integrante con su informacion
        return IntegranteReducido(
            id=integrante.id,
            apodo=integrante.apodo,
            pokemon=PokemonReducido(
                id=integrante.pokemon.pokemon_id,
                nombre=integrante.pokemon.pokemon_nombre,
                imagen=integrante.pokemon.pokemon_imagen,
                tipos=lista_tipos,
            ),
            movimientos=lista_movimientos,
        )
