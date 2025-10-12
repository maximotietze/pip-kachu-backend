from unittest.mock import MagicMock
import pytest
from fastapi.testclient import TestClient
from main import app

from dependencies.dependencies import get_database_equipos
from models.equipo import Equipo, EquipoReducido, EquipoCompleto, CrearEquipo
from models.integrante import (
    Integrante,
    IntegranteReducido,
    AgregarIntegrante,
    EditarIntegrante,
)
from models.movimiento import MovimientoReducido
from models.tipo import Tipo
from models.pokemon import PokemonReducido, PokemonIntegrante
from models.estadisticas import Estadistica


@pytest.fixture
def client():
    return TestClient(app)


mock_db = MagicMock()
app.dependency_overrides[get_database_equipos] = lambda: mock_db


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
equipo1 = Equipo(id=1, nombre="Equipo Rocket", integrantes=[viborita_reducido])
equipo_completo1 = EquipoCompleto(id=1, nombre="Equipo Rocket", integrantes=[viborita])
equipo_reducido1 = EquipoReducido(id=1, nombre="Equipo Rocket", cantidad_integrantes=1)
equipo_reducido2 = EquipoReducido(id=2, nombre="pip-kachu", cantidad_integrantes=0)


def test_list_equipos(client):
    mock_db.lista_equipos.return_value = [equipo_reducido1, equipo_reducido2]
    response = client.get("/api/equipos")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2
    assert content[0]["nombre"] == "Equipo Rocket"
    assert content[1]["nombre"] == "pip-kachu"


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


def test_create_equipo(client):
    mock_db.crear_equipo.return_value = Equipo(id=3, nombre="EsterEgg", integrantes=[])
    response = client.post("/api/equipos", json={"nombre": "EsterEgg"})
    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 3
    assert content["nombre"] == "EsterEgg"


def test_update_equipo(client):
    updated_equipo = Equipo(id=1, nombre="MirkoMon", integrantes=[viborita_reducido])
    mock_db.actualizar_equipo.return_value = updated_equipo
    response = client.put("/api/equipos/1", json={"nombre": "MirkoMon"})
    assert response.status_code == 200
    content = response.json()
    assert content["nombre"] == "MirkoMon"


def test_delete_equipo(client):
    mock_db.eliminar_equipo.return_value = equipo_completo1
    response = client.delete("/api/equipos/1")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["nombre"] == "Equipo Rocket"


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


def test_delete_integrante(client):
    mock_db.eliminar_integrante.return_value = viborita_reducido
    response = client.delete("/api/equipos/1/integrantes/2")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 2
    assert content["apodo"] == "Viborita"
