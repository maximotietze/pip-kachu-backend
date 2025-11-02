import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from fastapi import HTTPException

from main import app

from dependencies.dependencies import get_database_equipos
from database.equipo import DBEquipos

from models.equipo import Equipo, EquipoReducido, EquipoCompleto
from models.integrante import Integrante, IntegranteReducido
from models.movimiento import MovimientoReducido
from models.tipo import Tipo
from models.pokemon import PokemonReducido, PokemonIntegrante
from models.estadisticas import Estadistica
from tests.mock_utils import mock_session


# Fixtures
@pytest.fixture
def client():
    return TestClient(app)


# Mock de la base de datos
mock_db = MagicMock(DBEquipos)
app.dependency_overrides[get_database_equipos] = lambda: mock_db

# Datos de prueba
tipo_siniestro = Tipo(id=17, nombre="Siniestro")

estadisticas_ekans = Estadistica(
    ataque=60,
    defensa=44,
    ataque_especial=40,
    defensa_especial=54,
    puntos_de_golpe=35,
    velocidad=55,
)

ekans_reducido = PokemonReducido(
    id=23,
    nombre="Ekans",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/23.png",
    tipos=[tipo_siniestro],
)

ekans_integrante = PokemonIntegrante(
    id=23,
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/23.png",
    nombre="Ekans",
    estadisticas=estadisticas_ekans,
    tipos=[tipo_siniestro],
)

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
    pokemon=ekans_integrante,
    movimientos=[persecucion],
)

viborita_reducido = IntegranteReducido(
    id=2,
    apodo="Viborita",
    pokemon=ekans_reducido,
    movimientos=[persecucion],
)

# Equipos
equipo_completo1 = EquipoCompleto(id=1, nombre="Equipo Rocket", integrantes=[viborita])
equipo_reducido1 = EquipoReducido(id=1, nombre="Equipo Rocket", cantidad_integrantes=1)
equipo_reducido2 = EquipoReducido(id=2, nombre="pip-kachu", cantidad_integrantes=0)


# Test para listar los equipos
def test_list_equipos(client):
    mock_db.lista_equipos.return_value = [equipo_reducido1, equipo_reducido2]
    response = client.get("/api/equipos")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2
    assert content[0]["nombre"] == "Equipo Rocket"
    assert content[1]["nombre"] == "pip-kachu"
    mock_db.lista_equipos.assert_called_with(mock_session)


# Test para mostrar un equipo por id
def test_show_equipo(client):
    mock_db.mostrar_equipo.return_value = equipo_completo1
    response = client.get("/api/equipos/1")
    assert response.status_code == 200
    content = response.json()

    # Verifico datos del equipo
    assert content["nombre"] == "Equipo Rocket"
    integrante = content["integrantes"][0]
    assert integrante["apodo"] == "Viborita"

    # Verifico Pokémon e estadísticas
    pokemon = integrante["pokemon"]
    assert pokemon["nombre"] == "Ekans"
    assert (
        pokemon["imagen"]
        == "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/23.png"
    )
    estadisticas = pokemon["estadisticas"]
    assert estadisticas["ataque"] == 60
    assert estadisticas["defensa"] == 44
    assert estadisticas["ataque_especial"] == 40
    assert estadisticas["defensa_especial"] == 54
    assert estadisticas["puntos_de_golpe"] == 35
    assert estadisticas["velocidad"] == 55
    mock_db.mostrar_equipo.assert_called_with(1, mock_session)


# Test para mostrar si no hay un equipo con esa id
def test_show_equipo_inexistente(client):
    mock_db.mostrar_equipo.side_effect = HTTPException(
        status_code=404, detail="El equipo con id 99 no existe"
    )
    response = client.get("/api/equipos/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "El equipo con id 99 no existe"}
    mock_db.mostrar_equipo.assert_called_with(99, mock_session)


# Test para crear un nuevo equipo
def test_create_equipo(client):
    mock_db.crear_equipo.return_value = Equipo(id=3, nombre="EasterEgg", integrantes=[])
    response = client.post("/api/equipos", json={"nombre": "EasterEgg"})
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 3
    assert content["nombre"] == "EasterEgg"
    mock_db.crear_equipo.assert_called()


# Test para actualizar el nombre de un equipo
def test_update_equipo(client):
    updated_equipo = Equipo(id=1, nombre="MirkoMon", integrantes=[viborita_reducido])
    mock_db.actualizar_equipo.return_value = updated_equipo
    response = client.put("/api/equipos/1", json={"nombre": "MirkoMon"})
    assert response.status_code == 200
    content = response.json()
    assert content["nombre"] == "MirkoMon"
    mock_db.actualizar_equipo.assert_called()


# Test para eliminar un equipo
def test_delete_equipo(client):
    mock_db.eliminar_equipo.return_value = equipo_completo1
    response = client.delete("/api/equipos/1")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["nombre"] == "Equipo Rocket"
    mock_db.eliminar_equipo.assert_called_with(1, mock_session)


# Test para agregar un integrante a un equipo
def test_add_integrante(client):
    new_integrante = IntegranteReducido(
        id=3, apodo="Champion", pokemon=ekans_reducido, movimientos=[]
    )
    mock_db.agregar_integrante.return_value = new_integrante
    response = client.post(
        "/api/equipos/1/integrantes", json={"id_pokemon": 23, "apodo": "Champion"}
    )
    assert response.status_code == 200
    content = response.json()
    assert content["apodo"] == "Champion"
    mock_db.agregar_integrante.assert_called()


# Test para agregar un integrante con pokemon inexistente
def test_add_integrante_pokemon_inexistente(client):
    mock_db.agregar_integrante.side_effect = HTTPException(
        status_code=404, detail="El pokemon con id 999 no existe"
    )
    response = client.post(
        "/api/equipos/1/integrantes", json={"id_pokemon": 999, "apodo": "Ghost"}
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "El pokemon con id 999 no existe"}
    mock_db.agregar_integrante.assert_called()


# Test para agregar un movimiento a un integrante de un equipo
def test_add_movimiento_integrante(client):
    mock_db.agregar_movimiento.return_value = persecucion
    response = client.post(
        "/api/equipos/1/integrantes/2/movimientos", json={"id_movimiento": 228}
    )
    assert response.status_code == 200
    content = response.json()
    assert content["nombre"] == "Persecución"
    assert (
        content["efecto"]
        == "Has double power against, and can hit, Pokémon attempting to switch out."
    )
    mock_db.agregar_movimiento.assert_called()


# Test para agregar un movimiento inválido
def test_add_movimiento_invalido(client):
    mock_db.agregar_movimiento.side_effect = HTTPException(
        status_code=404, detail="Movimiento invalido"
    )
    response = client.post(
        "/api/equipos/1/integrantes/2/movimientos", json={"id_movimiento": 9999}
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "Movimiento invalido"}
    mock_db.agregar_movimiento.assert_called()


# Test para editar un integrante de un equipo
def test_edit_integrante(client):
    editar = IntegranteReducido(
        id=2, apodo="Campeón", pokemon=ekans_reducido, movimientos=[persecucion]
    )
    mock_db.editar_integrante.return_value = editar
    response = client.put(
        "/api/equipos/1/integrantes/2", json={"apodo": "Campeón", "movimientos": [228]}
    )
    assert response.status_code == 200
    content = response.json()
    assert content["apodo"] == "Campeón"
    assert content["movimientos"][0]["nombre"] == "Persecución"
    mock_db.editar_integrante.assert_called()


# Test para eliminar un integrante de un equipo
def test_delete_integrante(client):
    mock_db.eliminar_integrante.return_value = viborita_reducido
    response = client.delete("/api/equipos/1/integrantes/2")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 2
    assert content["apodo"] == "Viborita"
    mock_db.eliminar_integrante.assert_called_with(1, 2, mock_session)
