from contextlib import asynccontextmanager

from fastapi import FastAPI

from dependencies.dependencies import init_dep
from dependencies.sqlmodel import init_engine
from routes.routes import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_dep()
    init_engine()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(api_router)
