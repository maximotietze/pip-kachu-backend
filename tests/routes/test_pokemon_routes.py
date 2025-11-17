import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from fastapi import HTTPException

from main import app

from dependencies.dependencies import get_database_pokemons

from models.pokemon import Pokemon, PokemonReducido
from models.tipo import Tipo, TipoPokemon
from models.movimiento import MovimientoReducido
from models.estadisticas import Estadistica
from models.pokemon import PokemonEvolucion, FiltroPokemon
from database.pokemon import DBPokemons
from tests.mock_utils import mock_session


# Fixtures
@pytest.fixture
def client():
    return TestClient(app)


# Mock de la base de datos
mock_db = MagicMock(DBPokemons)
app.dependency_overrides[get_database_pokemons] = lambda: mock_db

# Datos de prueba
debilidades_veneno = [Tipo(id=5, nombre="Tierra"), Tipo(id=14, nombre="Psíquico")]


tipo_veneno = TipoPokemon(id=4, nombre="Veneno", debilidad=debilidades_veneno)

estadisticas_nidorina = Estadistica(
    ataque=62,
    defensa=67,
    ataque_especial=55,
    defensa_especial=55,
    puntos_de_golpe=70,
    velocidad=56,
)

evolucion_nidoqueen = PokemonEvolucion(
    id=31,
    nombre="nidoqueen",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/31.png",
)

movimiento_maquina = MovimientoReducido(
    id=32,
    nombre="Perforador",
    tipo=Tipo(id=1, nombre="Normal"),
    categoria="físico",
    potencia=0,
    precision=30,
    usos=5,
    efecto="Causes a one-hit KO.",
)

movimiento_nivel = MovimientoReducido(
    id=10,
    nombre="Arañazo",
    tipo=Tipo(id=1, nombre="Normal"),
    categoria="físico",
    potencia=40,
    precision=100,
    usos=35,
    efecto="Inflicts regular damage with no additional effect.",
)

nidorina = Pokemon(
    id=30,
    nombre="nidorina",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
    altura=0.8,
    peso=20.0,
    tipos=[tipo_veneno],
    estadisticas=estadisticas_nidorina,
    evoluciones=[evolucion_nidoqueen],
    movimientos_huevo=[],
    movimientos_maquina=[movimiento_maquina],
    movimientos_nivel=[movimiento_nivel],
)

nidorina_reducido = PokemonReducido(
    id=30,
    nombre="nidorina",
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/30.png",
    tipos=[Tipo(id=tipo_veneno.id, nombre=tipo_veneno.nombre)],
)


# Test que lista pokemons
def test_list_pokemon(client):
    mock_db.lista_pokemons.return_value = [nidorina_reducido]
    response = client.get("/api/pokemon/")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["id"] == 30
    assert content[0]["nombre"] == "nidorina"
    mock_db.lista_pokemons.assert_called_once_with(
        mock_session,
        FiltroPokemon(
            tipo=None, nombre_parcial=None, min_stat=None, limit=50, offset=0
        ),
    )


# Test que obtiene un pokemon por id
def test_obtener_pokemon_por_id(client):
    mock_db.buscar_pokemon.return_value = nidorina
    response = client.get("/api/pokemon/30")
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 30
    assert content["nombre"] == "nidorina"
    mock_db.buscar_pokemon.assert_called_with(mock_session, 30)


# Test para cuando un pokemon no existe
def test_obtener_pokemon_por_id_error(client):
    mock_db.buscar_pokemon.side_effect = HTTPException(
        status_code=404, detail="Pokémon no encontrado"
    )

    response = client.get("/api/pokemon/999")
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Pokémon no encontrado"
    mock_db.buscar_pokemon.assert_called_with(mock_session, 999)


# Tests para filtrar pokemons por tipo
def test_filtrar_pokemon_por_tipo(client):
    mock_db.filtrar_pokemons.return_value = [nidorina_reducido]
    response = client.get("/api/pokemon?tipo=4")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["id"] == 30
    mock_db.filtrar_pokemons.assert_called_with(
        mock_session, FiltroPokemon(tipo=4, limit=50, offset=0)
    )


# Test para filtrar pokemons por nombre parcial
def test_filtrar_pokemon_por_nombre(client):
    mock_db.filtrar_pokemons.return_value = [nidorina_reducido]
    response = client.get("/api/pokemon?nombre_parcial=nido")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["nombre"] == "nidorina"
    mock_db.filtrar_pokemons.assert_called_with(
        mock_session, FiltroPokemon(nombre_parcial="nido", limit=50, offset=0)
    )


# Test para filtrar pokemons por tipo y nombre parcial
def test_filtrar_pokemon_por_tipo_y_nombre(client):
    mock_db.filtrar_pokemons.return_value = [nidorina_reducido]
    response = client.get("/api/pokemon?tipo=4&nombre_parcial=nido")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["id"] == 30
    mock_db.filtrar_pokemons.assert_called_with(
        mock_session, FiltroPokemon(tipo=4, nombre_parcial="nido", limit=50, offset=0)
    )


def test_filtrar_por_min_stat(client):
    mock_db.filtrar_pokemons.return_value = [nidorina_reducido]
    response = client.get("/api/pokemon?min_stat=60")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["id"] == 30
    mock_db.filtrar_pokemons.assert_called_with(
        mock_session, FiltroPokemon(min_stat=60, limit=50, offset=0)
    )


def test_filtrar_por_tipo_nombre_y_min_stat(client):
    mock_db.filtrar_pokemons.return_value = [nidorina_reducido]
    response = client.get("/api/pokemon?tipo=4&nombre_parcial=nido&min_stat=50")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["id"] == 30
    mock_db.filtrar_pokemons.assert_called_with(
        mock_session,
        FiltroPokemon(tipo=4, nombre_parcial="nido", min_stat=50, limit=50, offset=0),
    )


# Test de filtrar pokemons cuando no hay coincidencias
def test_filtrar_pokemon_error(client):
    mock_db.filtrar_pokemons.side_effect = HTTPException(
        status_code=404, detail="No se encontraron Pokémon"
    )

    response = client.get("/api/pokemon?tipo=200000")
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "No se encontraron Pokémon"
    mock_db.filtrar_pokemons.assert_called_with(
        mock_session, FiltroPokemon(tipo=200000, limit=50, offset=0)
    )


def test_filtrar_por_min_stat_no_encontrado(client):
    mock_db.filtrar_pokemons.side_effect = HTTPException(
        status_code=404, detail="No se encontraron Pokémon"
    )
    response = client.get("/api/pokemon?min_stat=90000000")
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "No se encontraron Pokémon"
    mock_db.filtrar_pokemons.assert_called_with(
        mock_session, FiltroPokemon(min_stat=90000000, limit=50, offset=0)
    )
