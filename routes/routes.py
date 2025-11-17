from fastapi import APIRouter

from routes import pokemon, movimientos, equipos, tipos

api_router = APIRouter(prefix="/api")

# Creamos los prefijos de los distintos routers
api_router.include_router(pokemon.router, prefix="/pokemon", tags=["pokemon"])
api_router.include_router(
    movimientos.router, prefix="/movimientos", tags=["movimientos"]
)
api_router.include_router(equipos.router, prefix="/equipos", tags=["equipos"])
api_router.include_router(tipos.router, prefix="/tipos", tags=["tipos"])
