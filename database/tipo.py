from sqlmodel import Session, select
from models.tipo import Tipo
from models.tablas import Tipo as TipoTabla
from fastapi import HTTPException, status


class DBTipos:
    def lista_tipos(self, session: Session) -> list[Tipo]:
        query = select(TipoTabla)
        tipos = session.exec(query).all()
        if not tipos:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontraron tipos",
            )
        lista_tipos: list[Tipo] = []
        for tipo in tipos:
            lista_tipos.append(Tipo(id=tipo.id, nombre=tipo.nombre))
        return lista_tipos
