-- SQLite
SELECT pokemon.*, pokemontipo.* FROM pokemon JOIN pokemontipo ON pokemon.id == pokemontipo.pokemon_id;