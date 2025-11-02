import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from fastapi import HTTPException

from main import app
from dependencies.dependencies import get_database_tipos
from models.tipo import Tipo
from database.tipo import DBTipos
from tests.mock_utils import mock_session


# Fixtures
@pytest.fixture
def client():
    return TestClient(app)


# Mock de la DB
mock_db = MagicMock(DBTipos)
app.dependency_overrides[get_database_tipos] = lambda: mock_db

# Datos de prueba
tipo_normal = Tipo(id=1, nombre="Normal")
tipo_fuego = Tipo(id=2, nombre="Fuego")


def test_listar_tipos(client):
    mock_db.lista_tipos.return_value = [tipo_normal, tipo_fuego]
    response = client.get("/api/tipos/")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2
    assert content[0]["id"] == 1
    assert content[0]["nombre"] == "Normal"
    assert content[1]["id"] == 2
    assert content[1]["nombre"] == "Fuego"
    mock_db.lista_tipos.assert_called_once_with(mock_session)


def test_listar_tipos_no_encontrado(client):
    mock_db.lista_tipos.side_effect = HTTPException(
        status_code=404, detail="No se encontraron tipos"
    )
    response = client.get("/api/tipos/")
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "No se encontraron tipos"
    mock_db.lista_tipos.assert_called_with(mock_session)
