-- SQLite
SELECT Pokemon.*, Estadistica.ataque FROM Pokemon JOIN Estadistica ON Pokemon.pokemon_id = Estadistica.pokemon_id;