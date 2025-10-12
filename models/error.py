from pydantic import BaseModel

# Clase para mostrar los errores de la API


class Error(BaseModel):
    detalle: str
