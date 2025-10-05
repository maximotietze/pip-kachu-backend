from fastapi import APIRouter, status

from dependencies.dependencies import DBEquiposDep
from models.equipo import Equipo, EquipoReducido
from models.error import Error

router = APIRouter()


@router.get("")
def list(db: DBEquiposDep) -> list[EquipoReducido]:
    return db.lista_equipos()

@router.get("/{id}",responses={status.HTTP_404_NOT_FOUND :{"model":Error} })
def show(db:DBEquiposDep,id:int)-> Equipo :
    return db.mostrar_equipo(id)

@router.post("",status_code=status.HTTP_201_CREATED)
def create(db:DBEquiposDep,equipo_a_crear: str)->Equipo:
    equipo=db.crear_equipo(equipo_a_crear)
    return equipo

#@router.put("/{id_equipo}",responses={status.HTTP_404_NOT_FOUND:{"model":Error}})
#def update(db:DBEquiposDep,id_equipo:int,actualizar_equipo:)
            








#api_router.include_router(equipos.router, prefix="/api/equipos", tags=["equipos"])

'''
class Equipo(BaseModel):
    id: int
    nombre: str
    integrantes: list[Integrante]

class EquipoReducido(BaseModel):
    id: int
    nombre: str
    cantidad_integrantes: int

class CrearEquipo(BaseModel):
    nombre: str

class ActualizarEquipo(BaseModel):
    nombre:str 


class Integrante(BaseModel):
    id: int
    apodo: str
    pokemon: PokemonIntegrante
    movimientos: list[Movimiento] 


class AgregarIntegrante(BaseModel):
    id_pokemon: int
    apodo: str


class EditarIntegrante(BaseModel):
    apodo: str
    movimientos: list[int] 

'''

