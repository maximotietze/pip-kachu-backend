from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient
from fastapi import HTTPException
from main import app

from dependencies.dependencies import get_database_equipos
from models.equipo import Equipo, EquipoReducido
from models.integrante import Integrante
from models.movimiento import MovimientoReducido
from models.tipo import Tipo
from models.pokemon import PokemonReducido


@pytest.fixture
def client():
    return TestClient(app)


mock_db = MagicMock()
app.dependency_overrides[get_database_equipos] = lambda: mock_db


# Tipos
tipo_siniestro = Tipo(id=17, nombre="Siniestro")

# Pokémon de prueba
ekans = PokemonReducido(
    id=23,
    nombre="ekans",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/23.png",
    tipos=[tipo_siniestro],
)

# Movimientos de prueba
persecucion = MovimientoReducido(
    id=228,
    nombre="Persecución",
    tipo=tipo_siniestro,
    categoria="físico",
    potencia=40,
    precision=100,
    usos=20,
    efecto="Has double power against, and can hit, Pokémon attempting to switch out.",
)

# Integrantes
viborita = Integrante(
    id=2,
    apodo="Viborita",
    pokemon=ekans,
    movimientos=[persecucion],
)

# Equipos
equipo1 = Equipo(id=1, nombre="Equipo Rocket", integrantes=[viborita])
equipo_reducido1 = EquipoReducido(id=1, nombre="Equipo Rocket", cantidad_integrantes=1)

equipo2 = Equipo(id=2, nombre="pip --kachu", integrantes=[])
equipo_reducido2 = EquipoReducido(id=2, nombre="pip --kachu", cantidad_integrantes=0)


# Tests de equipos


def test_list_equipos(client):
    mock_db.lista_equipos.return_value = [equipo_reducido1, equipo_reducido2]

    response = client.get("/api/equipos")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2
    assert content[0]["id"] == 1
    assert content[0]["cantidad_integrantes"] == 1
    assert content[1]["cantidad_integrantes"] == 0


def test_show_equipo(client):
    mock_db.mostrar_equipo.return_value = equipo1

    response = client.get("/api/equipos/1")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["nombre"] == "Equipo Rocket"
    assert content["integrantes"][0]["apodo"] == "Viborita"
    assert content["integrantes"][0]["pokemon"]["nombre"] == "ekans"
    assert content["integrantes"][0]["movimientos"][0]["nombre"] == "Persecución"


def test_show_equipo_no_encontrado(client):
    mock_db.mostrar_equipo.side_effect = HTTPException(
        status_code=404, detail="Equipo no encontrado"
    )

    response = client.get("/api/equipos/999")
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Equipo no encontrado"


def test_create_equipo(client):
    mock_db.crear_equipo.return_value = Equipo(id=3, nombre="EsterEgg", integrantes=[])

    response = client.post("/api/equipos", json={"nombre": "EsterEgg"})
    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 3
    assert content["nombre"] == "EsterEgg"
    assert content["integrantes"] == []


def test_update_equipo(client):
    updated_equipo = Equipo(id=1, nombre="Team Jesus", integrantes=[viborita])
    mock_db.modificar.return_value = updated_equipo

    response = client.put("/api/equipos/1", json={"nombre": "Team Jesus"})
    assert response.status_code == 200
    content = response.json()
    assert content["nombre"] == "Team Jesus"


def test_delete_equipo(client):
    mock_db.eliminar_equipo.return_value = equipo1

    response = client.delete("/api/equipos/1")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["integrantes"][0]["apodo"] == "Viborita"


# Tests de integrantes


def test_add_integrante(client):
    new_integrante = Integrante(id=3, apodo="Champion", pokemon=ekans, movimientos=[])
    mock_db.agregar_integrante.return_value = new_integrante

    response = client.post(
        "/api/equipos/1/integrantes", json={"id_pokemon": 23, "apodo": "Champion"}
    )
    assert response.status_code == 200
    content = response.json()
    assert content["apodo"] == "Champion"
    assert content["pokemon"]["nombre"] == "ekans"


def test_add_movimiento_integrante(client):
    mock_db.agregar_movimiento_integrante.return_value = persecucion

    response = client.post(
        "/api/equipos/1/integrantes/2/movimientos", json={"id_movimiento": 228}
    )
    assert response.status_code == 200
    content = response.json()
    assert content["nombre"] == "Persecución"


def test_add_integrante_mas_de_6(client):
    mock_db.agregar_integrante.side_effect = HTTPException(
        status_code=400, detail="No se puede agregar más de 6 integrantes"
    )
    response = client.post(
        "/api/equipos/1/integrantes", json={"id_pokemon": 25, "apodo": "Mirkomon"}
    )
    assert response.status_code == 400
    content = response.json()
    assert content["detail"] == "No se puede agregar más de 6 integrantes"


def test_edit_integrante(client):
    editar = Integrante(id=2, apodo="Campeón", pokemon=ekans, movimientos=[persecucion])
    mock_db.editar_integrante_equipo.return_value = editar

    response = client.put(
        "/api/equipos/1/integrantes/2", json={"apodo": "Campeón", "movimientos": [228]}
    )
    assert response.status_code == 200
    content = response.json()
    assert content["apodo"] == "Campeón"
    assert content["movimientos"][0]["nombre"] == "Persecución"


def test_delete_integrante(client):
    mock_db.eliminar_integrante.return_value = viborita

    response = client.delete("/api/equipos/1/integrantes/2")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 2
    assert content["apodo"] == "Viborita"
