from sqlmodel import Session, select
from models.tipo import Tipo
from models.tablas import Tipo as TipoTabla


class DBTipos:
    # Funcion que lista todos los tipos
    def lista_tipos(self, session: Session) -> list[Tipo]:
        query = select(TipoTabla)
        tipos = session.exec(query).all()
        lista_tipos: list[Tipo] = []
        for tipo in tipos:
            lista_tipos.append(Tipo(id=tipo.id, nombre=tipo.nombre))
        return lista_tipos
