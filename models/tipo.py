from pydantic import BaseModel
from sqlmodel import SQLModel, Field, Relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # import only for type checking / IDE hints to avoid runtime circular import
    from models.pokemon import Pokemon

# Clases relacionadas con los tipos de un pokemon y movimiento


class Tipos(BaseModel):
    id: int
    nombre: str


class PokemonTipo(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True, foreign_key="pokemon.pokemon_id")
    tipo_id: int = Field(primary_key=True, foreign_key="tipo.tipo_id")


class Tipo(SQLModel, table=True):
    tipo_id: int = Field(primary_key=True)
    nombre: str
    pokemons: list["Pokemon"] = Relationship(
        back_populates="tipos", link_model=PokemonTipo
    )


"""class TipoDebilidad(SQLModel, table=True):
    tipo_id: int = Field(primary_key=True, foreign_key="Tipo.tipo_id")
    tipo_debilidad_id: int = Field(primary_key=True, foreign_key="Tipo.tipo_id")
    tipos: Tipo = Relationship(back_populates="debilidades")"""


class TipoPokemon(BaseModel):
    id: int
    nombre: str
    debilidad: list[Tipo]
