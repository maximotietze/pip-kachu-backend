import pytest

from database.pokemon import DBPokemons

from models.pokemon import Pokemon, PokemonEvolucion, PokemonReducido
from models.estadisticas import Estadistica
from models.tipo import Tipo, TipoPokemon
from models.movimiento import MovimientoReducido

from fastapi import HTTPException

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
    imagen="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/31.png",
    nombre="nidoqueen",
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


# Fixture para la base de datos de pokemons
@pytest.fixture
def db():
    return DBPokemons()


class TestDBPokemons:
    # Test para verificar que la lista de pokemons está vacía inicialmente
    def test_lista_vacia(self, db):
        assert db.lista_pokemon_reducido() == []

    # Test para cargar pokemons y buscar uno por id
    def test_cargar_y_listar(self, db):
        db.cargar_pokemons([nidorina])

        assert db.lista_pokemon_reducido() == [nidorina_reducido]

    # Test para buscar un pokemon válido por id
    def test_buscar_valido(self, db):
        db.cargar_pokemons([nidorina])
        encontrado = db.buscar_pokemon(30)

        assert encontrado == nidorina

    # Test para buscar un pokemon inexistente y verificar que lanza una excepción
    def test_buscar_no_existente(self, db):
        db.cargar_pokemons([nidorina])
        with pytest.raises(HTTPException, match="404: Pokemon no encontrado"):
            db.buscar_pokemon(999)

    # Tests para filtrar pokemons por tipo
    def test_filtrar_por_tipo(self, db):
        db.cargar_pokemons([nidorina])
        filtrados = db.filtrar_pokemons(tipo=4)
        assert filtrados == [nidorina_reducido]

    # Tests para filtrar pokemons por nombre parcial
    def test_filtrar_por_nombre_parcial(self, db):
        db.cargar_pokemons([nidorina])
        filtrados = db.filtrar_pokemons(nombre_parcial="nido")
        assert filtrados == [nidorina_reducido]

    # Tests para filtrar pokemons por tipo y nombre parcial
    def test_filtrar_por_tipo_y_nombre(self, db):
        db.cargar_pokemons([nidorina])
        filtrados = db.filtrar_pokemons(tipo=4, nombre_parcial="nido")
        assert filtrados == [nidorina_reducido]

    # Test para filtrar pokemons con filtros que no coinciden con ningún pokemon
    def test_filtrar_no_encontrado(self, db):
        db.cargar_pokemons([nidorina])
        filtrados = db.filtrar_pokemons(tipo=99, nombre_parcial="zz")
        assert filtrados == []
