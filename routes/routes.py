from fastapi import APIRouter

from routes import pokemon, movimientos, equipos, integrantes

api_router = APIRouter()
api_router.include_router(pokemon.router, prefix="/api/pokemon", tags=["pokemon"])
api_router.include_router(
    movimientos.router, prefix="/api/movimientos", tags=["movimientos"]
)
api_router.include_router(equipos.router, prefix="/api/equipos", tags=["equipos"])
api_router.include_router(integrantes.router, prefix="/api/equipos", tags=["equipos"])
