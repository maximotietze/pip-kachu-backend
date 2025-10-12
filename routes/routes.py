from fastapi import APIRouter

from routes import pokemon, movimientos, equipos

api_router = APIRouter()

# Creamos los prefijos de los distintos routers
api_router.include_router(pokemon.router, prefix="/api/pokemon", tags=["pokemon"])
api_router.include_router(
    movimientos.router, prefix="/api/movimientos", tags=["movimientos"]
)
api_router.include_router(equipos.router, prefix="/api/equipos", tags=["equipos"])
