from sqlmodel import Session, select
from models.tipo import Tipo
from models.tablas import Tipo as TipoTabla


class DBTipos:
    def lista_tipos(self, session: Session):
        query = select(TipoTabla)
        tipos = session.exec(query).all()
        lista_tipos = []
        for tipo in tipos:
            lista_tipos.append(Tipo(id=tipo.tipo_id, nombre=tipo.nombre))
        return lista_tipos
