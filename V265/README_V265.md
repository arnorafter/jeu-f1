# V265 — génération déterministe des graines de saison

V265 prend le nom/identifiant de saison saisi par le joueur et produit une graine technique stable pour chacun des 18 GP officiels. Le même identifiant produit les mêmes graines ; un identifiant différent produit une autre série. La génération repose sur SHA-256, sans aléatoire dépendant de l'heure ou de la machine.

Les graines explicitement fournies sont conservées à l'identique. Les clés de GP inconnues, les identifiants vides/trop longs et les graines hors plage entière 0..2^63-1 sont refusés.

Cette fonction ne calcule aucun chrono, carburant, météo, pneu ou stratégie et ne lance aucune course. Elle ne modifie aucun paramètre sportif : elle remplit uniquement le champ technique seed déjà déclaré auto-assignable dans le contrat V117/V264.

API : POST /api/new-game/seeds avec { "schema_version": 1, "season_identity": "Saison 2027", "existing_seeds": {} }.

Tests : python -m unittest V265.test_season_seed_generator_v265 -v
