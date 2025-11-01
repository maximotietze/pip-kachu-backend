from sqlmodel import SQLModel, Field, Relationship


class Evolucion(SQLModel, table=True):
    id_evolucion: int = Field(
        default=None, foreign_key="pokemon.pokemon_id", primary_key=True
    )
    pokemon_id: int = Field(
        default=None, foreign_key="pokemon.pokemon_id", primary_key=True
    )


class Pokemon(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True)
    pokemon_nombre: str
    pokemon_imagen: str
    pokemon_altura: float
    pokemon_peso: float
    tipos: list["PokemonTipo"] = Relationship(back_populates="pokemon")
    movimientos: list["PokemonMovimiento"] = Relationship(back_populates="pokemon")
    estadisticas: "Estadistica" = Relationship(back_populates="pokemon")
    evoluciones: list["Pokemon"] = Relationship(
        back_populates=None,
        link_model=Evolucion,
        sa_relationship_kwargs={
            "primaryjoin": "Pokemon.pokemon_id == Evolucion.pokemon_id",
            "secondaryjoin": "Pokemon.pokemon_id == Evolucion.id_evolucion",
        },
    )
    integrantes: list["Integrante"] = Relationship(back_populates="pokemon")


class Equipo(SQLModel, table=True):
    equipo_id: int = Field(primary_key=True)
    nombre: str
    integrantes: list["Integrante"] = Relationship(back_populates="equipo")


class IntegranteMovimiento(SQLModel, table=True):
    id_movimiento: int = Field(foreign_key="movimiento.move_id", primary_key=True)
    id_integrante: int = Field(foreign_key="integrante.id", primary_key=True)


class Integrante(SQLModel, table=True):
    id: int = Field(primary_key=True)
    apodo: str
    pokemon_id: int = Field(foreign_key="pokemon.pokemon_id")
    equipo_id: int = Field(foreign_key="equipo.equipo_id")
    pokemon: "Pokemon" = Relationship(back_populates="integrantes")
    equipo: "Equipo" = Relationship(back_populates="integrantes")
    movimientos: list["Movimiento"] = Relationship(
        back_populates="integrantes", link_model=IntegranteMovimiento
    )


class Debilidad(SQLModel, table=True):
    tipo_id: int = Field(default=None, foreign_key="tipo.tipo_id", primary_key=True)
    tipo_debilidad_id: int = Field(
        default=None, foreign_key="tipo.tipo_id", primary_key=True
    )


class Tipo(SQLModel, table=True):
    tipo_id: int = Field(primary_key=True)
    nombre: str

    pokemones_tipo_1: list["PokemonTipo"] = Relationship(
        back_populates="tipo_1",
        sa_relationship_kwargs={"foreign_keys": "[PokemonTipo.tipo_id_1]"},
    )
    pokemones_tipo_2: list["PokemonTipo"] = Relationship(
        back_populates="tipo_2",
        sa_relationship_kwargs={"foreign_keys": "[PokemonTipo.tipo_id_2]"},
    )
    movimientos: list["Movimiento"] = Relationship(back_populates="tipo")
    debilidades: list["Tipo"] = Relationship(
        link_model=Debilidad,
        sa_relationship_kwargs={
            "primaryjoin": "Tipo.tipo_id==Debilidad.tipo_id",
            "secondaryjoin": "Tipo.tipo_id==Debilidad.tipo_debilidad_id",
        },
    )


class Estadistica(SQLModel, table=True):
    pokemon_id: int = Field(
        default=None, foreign_key="pokemon.pokemon_id", primary_key=True
    )
    ataque: int
    defensa: int
    ataque_especial: int
    defensa_especial: int
    puntos_de_golpe: int
    velocidad: int
    pokemon: "Pokemon" = Relationship(back_populates="estadisticas")


class PokemonTipo(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True, foreign_key="pokemon.pokemon_id")
    tipo_id_1: int = Field(foreign_key="tipo.tipo_id")
    tipo_id_2: int | None = Field(default=None, foreign_key="tipo.tipo_id")

    pokemon: "Pokemon" = Relationship(back_populates="tipos")
    tipo_1: "Tipo" = Relationship(
        back_populates="pokemones_tipo_1",
        sa_relationship_kwargs={"foreign_keys": "[PokemonTipo.tipo_id_1]"},
    )
    tipo_2: "Tipo" = Relationship(
        back_populates="pokemones_tipo_2",
        sa_relationship_kwargs={"foreign_keys": "[PokemonTipo.tipo_id_2]"},
    )


class Movimiento(SQLModel, table=True):
    move_id: int = Field(primary_key=True)
    nombre: str
    tipo_id: int = Field(foreign_key="tipo.tipo_id")
    categoria: str
    potencia: int
    precision: int
    usos: int
    efecto: str
    tipo: Tipo = Relationship(back_populates="movimientos")
    pokemons: list["PokemonMovimiento"] = Relationship(back_populates="movimiento")
    integrantes: list["Integrante"] = Relationship(
        back_populates="movimientos", link_model=IntegranteMovimiento
    )


class PokemonMovimiento(SQLModel, table=True):
    pokemon_id: int = Field(primary_key=True, foreign_key="pokemon.pokemon_id")
    move_id: int = Field(primary_key=True, foreign_key="movimiento.move_id")
    method_id: int = Field(primary_key=True)

    pokemon: "Pokemon" = Relationship(back_populates="movimientos")
    movimiento: "Movimiento" = Relationship(back_populates="pokemons")
