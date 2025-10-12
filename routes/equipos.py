from fastapi import APIRouter, status
from models.integrante import AgregarIntegrante, Integrante, EditarIntegrante
from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido, CrearEquipo
from models.pokemon import Pokemon, PokemonReducido
from models.movimiento import AgregarMovimiento, MovimientoReducido

router = APIRouter()


@router.get("/{id_equipo}")
def lista(db: DBEquiposDep, id_equipo: int) -> Equipo:
    return db.mostrar_equipo(id_equipo)


@router.get("")
def lista(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()


@router.post("", status_code=status.HTTP_201_CREATED)
def create(db: DBEquiposDep, equipo_a_crear: CrearEquipo) -> Equipo:
    return db.crear_equipo(equipo_a_crear)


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
