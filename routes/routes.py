from fastapi import APIRouter

from routes import pokemon

api_router = APIRouter()
api_router.include_router(pokemon.router, prefix="/api", tags=["api"])
