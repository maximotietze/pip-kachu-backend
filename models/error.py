from pydantic import BaseModel


class Error(BaseModel):
    detalle: str
