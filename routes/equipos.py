from fastapi import APIRouter, status
from models.integrante import AgregarIntegrante, Integrante, EditarIntegrante
from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido, CrearEquipo
<<<<<<< HEAD
from models.error import Error
from models.integrante import AgregarIntegrante, Integrante, EditarIntegrante
=======
>>>>>>> deda278c640beb8e22043ad66461064a2e30fd78
from models.pokemon import Pokemon, PokemonReducido
from models.movimiento import AgregarMovimiento, MovimientoReducido

router = APIRouter()


@router.get("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def show_equipo(db: DBEquiposDep, equipo_id: int) -> Equipo:
    return db.mostrar_equipo(equipo_id)


@router.get("")
<<<<<<< HEAD
def list_equipos(db: DBEquiposDep) -> list[EquipoReducido]:
=======
def lista(db: DBEquiposDep) -> list[EquipoReducido]:
>>>>>>> deda278c640beb8e22043ad66461064a2e30fd78
    return db.lista_equipos()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_equipo(db: DBEquiposDep, equipo_data: CrearEquipo) -> Equipo:
    return db.crear_equipo(equipo_data)


<<<<<<< HEAD
@router.put(
    "/{equipo_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def update_equipo(db: DBEquiposDep, equipo_id: int, nuevo_nombre: CrearEquipo):
    return db.actualizar_equipo(equipo_id, nuevo_nombre)


@router.delete("/{equipo_id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}})
def delete_equipo(db: DBEquiposDep, equipo_id: int) -> Equipo:
    return db.eliminar_equipo(equipo_id)


@router.post("/{equipo_id}/integrantes")
def add_integrante(
    equipo_id: int, db: DBEquiposDep, integrante_data: AgregarIntegrante
) -> Integrante:
    return db.agregar_integrante(equipo_id, integrante_data)


@router.post("/{equipo_id}/integrantes/{integrante_id}/movimientos")
def add_movimiento_integrante(
    equipo_id: int,
    integrante_id: int,
    movimiento_data: AgregarMovimiento,
    db: DBEquiposDep,
) -> MovimientoReducido:
    return db.agregar_movimiento(equipo_id, integrante_id, movimiento_data)


@router.put("/{equipo_id}/integrantes/{integrante_id}")
def update_integrante(
    equipo_id: int,
    integrante_id: int,
    db: DBEquiposDep,
    integrante_data: EditarIntegrante,
) -> Integrante:
    return db.editar_integrante(equipo_id, integrante_id, integrante_data)


@router.delete(
    "/{equipo_id}/integrantes/{integrante_id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def delete_integrante(
    db: DBEquiposDep, equipo_id: int, integrante_id: int
) -> Integrante:
    return db.eliminar_integrante(equipo_id, integrante_id)
=======
@router.put("/{id_equipo}")
def update(db: DBEquiposDep, id_equipo: int, nombre_equipo: CrearEquipo) -> Equipo:
    return db.actualizar_equipo(id_equipo, nombre_equipo)


@router.delete("/{id_equipo}")
def delete(db: DBEquiposDep, id_equipo: int) -> Equipo:
    return db.eliminar_equipo(id_equipo)


@router.post("/{id_equipo}/integrantes", response_model=Integrante)
def create(
    db: DBEquiposDep, id_equipo: int, integrante_nuevo: AgregarIntegrante
) -> Integrante:
    return db.agregar_integrante(id_equipo, integrante_nuevo)


@router.post(
    "/{id_equipo}/integrantes/{id_integrante}/movimientos",
    response_model=MovimientoReducido,
)
def create(
    db: DBEquiposDep, id_equipo: int, id_integrante: int, movimiento: AgregarMovimiento
) -> MovimientoReducido:
    return db.agregar_movimiento(id_equipo, id_integrante, movimiento)


@router.put("/{id_equipo}/integrantes/{id_integrante}", response_model=Integrante)
def update(
    db: DBEquiposDep,
    id_equipo: int,
    id_integrante: int,
    integrante_info: EditarIntegrante,
) -> Integrante:
    return db.editar_integrante(id_equipo, id_integrante, integrante_info)


@router.delete("/{id_equipo}/integrantes/{id_integrante}")
def delete(db: DBEquiposDep, id_equipo: int, id_integrante: int) -> Integrante:
    return db.eliminar_integrante(id_equipo, id_integrante)
>>>>>>> deda278c640beb8e22043ad66461064a2e30fd78
