import pytest
from unittest.mock import MagicMock

from main import app

from fastapi.testclient import TestClient
from fastapi import HTTPException

from dependencies.dependencies import get_database_movimientos

from models.movimiento import Movimiento, MovimientoReducido, PokemonMovimiento
from models.tipo import Tipo
from models.movimiento import FiltroMovimiento
from tests.mock_utils import mock_session


# Fixtures
@pytest.fixture
def client():
    return TestClient(app)


# Mock de la base de datos
mock_db = MagicMock()
app.dependency_overrides[get_database_movimientos] = lambda: mock_db

# Tipos
tipo_normal = Tipo(id=1, nombre="Normal")
tipo_lucha = Tipo(id=2, nombre="Lucha")

# Pokemon que aprenden  los movimientos
pokemon_huevo = PokemonMovimiento(
    id=32,
    nombre="nidoran-m",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/32.png",
    altura=0.5,
    peso=9.0,
)
pokemon_nivel = PokemonMovimiento(
    id=33,
    nombre="nidorino",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/33.png",
    altura=0.9,
    peso=19.5,
)
pokemon_maquina = PokemonMovimiento(
    id=30,
    nombre="nidorina",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
    altura=0.8,
    peso=20.0,
)

# Movimientos reducidos para el test de list
perforador_reducido = MovimientoReducido(
    id=32,
    nombre="Perforador",
    tipo=tipo_normal,
    categoria="físico",
    potencia=0,
    precision=30,
    usos=5,
    efecto="Causes a one-hit KO.",
)
puño_cometido_reducido = MovimientoReducido(
    id=33,
    nombre="Puño Cometido",
    tipo=tipo_lucha,
    categoria="físico",
    potencia=40,
    precision=100,
    usos=35,
    efecto="Regular damage with no additional effect.",
)

# Movimientos completos para el test de show
perforador = Movimiento(
    id=32,
    nombre="Perforador",
    tipo=tipo_normal,
    categoria="físico",
    potencia=0,
    precision=30,
    usos=5,
    efecto="Causes a one-hit KO.",
    pokemon_por_huevo=[pokemon_huevo],
    pokemon_por_nivel=[pokemon_nivel],
    pokemon_por_maquina=[pokemon_maquina],
)
puño_cometido = Movimiento(
    id=33,
    nombre="Puño Cometido",
    tipo=tipo_lucha,
    categoria="físico",
    potencia=40,
    precision=100,
    usos=35,
    efecto="Regular damage with no additional effect.",
    pokemon_por_huevo=[],
    pokemon_por_nivel=[],
    pokemon_por_maquina=[],
)


# Test que lista movimientos
def test_list_movimientos(client):
    mock_db.lista_movimientos.return_value = [
        perforador_reducido,
        puño_cometido_reducido,
    ]
    response = client.get("/api/movimientos")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2
    assert content[0]["nombre"] == "Perforador"
    assert content[1]["nombre"] == "Puño Cometido"
    mock_db.lista_movimientos.assert_called_once_with(
        mock_session, FiltroMovimiento(limit=50, offset=0)
    )


# Test que muestra un movimiento por id
def test_show_movimiento(client):
    mock_db.buscar_movimiento.return_value = perforador
    response = client.get("/api/movimientos/32")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 32
    assert content["nombre"] == "Perforador"
    assert content["pokemon_por_huevo"][0]["nombre"] == "nidoran-m"
    assert content["pokemon_por_nivel"][0]["nombre"] == "nidorino"
    assert content["pokemon_por_maquina"][0]["nombre"] == "nidorina"
    mock_db.buscar_movimiento.assert_called_once_with(mock_session, 32)


# Test que muestra si el movimiento por id no existe
def test_show_movimiento_error(client):
    mock_db.buscar_movimiento.side_effect = HTTPException(
        status_code=404, detail="Movimiento no encontrado"
    )

    response = client.get("/api/movimientos/999")
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Movimiento no encontrado"
    mock_db.buscar_movimiento.assert_called_with(mock_session, 999)


def test_filtrar_movimientos(client):
    mock_db.filtrar_movimientos.return_value = [perforador_reducido]
    response = client.get("/api/movimientos?tipo=1")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["id"] == 32
    mock_db.filtrar_movimientos.assert_called_once_with(
        mock_session, FiltroMovimiento(tipo=1, limit=50, offset=0)
    )


def test_filtrar_movimientos_nombre_parcial(client):
    mock_db.filtrar_movimientos.return_value = [puño_cometido_reducido]
    response = client.get("/api/movimientos?nombre_parcial=Puño")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["nombre"] == "Puño Cometido"
    mock_db.filtrar_movimientos.assert_called_with(
        mock_session, FiltroMovimiento(nombre_parcial="Puño", limit=50, offset=0)
    )


def test_filtrar_movimientos_tipo_y_nombre(client):
    mock_db.filtrar_movimientos.return_value = [puño_cometido_reducido]
    response = client.get("/api/movimientos?tipo=2&nombre_parcial=Puño")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["id"] == 33
    mock_db.filtrar_movimientos.assert_called_with(
        mock_session,
        FiltroMovimiento(tipo=2, nombre_parcial="Puño", limit=50, offset=0),
    )


def test_filtrar_movimientos_no_encontrado(client):
    mock_db.filtrar_movimientos.side_effect = HTTPException(
        status_code=404, detail="No se encontraron movimientos"
    )

    response = client.get(
        "/api/movimientos?tipo=9000&nombre_parcial=UN NIÑO FLOTO SOBRE MI Y VOLO UN AUTO CON SU RAYO LASER"
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "No se encontraron movimientos"}

    mock_db.filtrar_movimientos.assert_called_with(
        mock_session,
        FiltroMovimiento(
            tipo=9000,
            nombre_parcial="UN NIÑO FLOTO SOBRE MI Y VOLO UN AUTO CON SU RAYO LASER",
            limit=50,
            offset=0,
        ),
    )
