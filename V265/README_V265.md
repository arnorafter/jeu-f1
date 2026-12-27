# V265 — génération déterministe des graines de saison

V265 prend l'identifiant de saison saisi par le joueur et produit une graine technique stable pour chacun des 18 GP officiels. Le même identifiant produit les mêmes graines ; un identifiant différent produit une autre série. La génération repose sur SHA-256, sans aléatoire dépendant de l'heure ou de la machine.

Les graines explicitement fournies sont conservées à l'identique. Les clés de GP inconnues, les identifiants vides/trop longs et les graines hors plage entière 0..2^63-1 sont refusés.

Cette fonction ne calcule aucun chrono, carburant, météo, pneu ou stratégie et ne lance aucune course. Elle remplit uniquement le champ technique seed déjà déclaré auto-assignable dans le contrat V117/V264.

API : POST /api/new-game/seeds avec { "schema_version": 1, "season_identity": "Saison 2027", "existing_seeds": {} }.

Tests : python -m unittest V265.test_season_seed_generator_v265 V265.test_runtime_contract_v265 -v


## V266 — intégration dans Nouvelle partie

- Le panneau d'identité de saison permet de prévisualiser les 18 graines via `POST /api/new-game/seeds`.
- À l'enregistrement du brouillon, le formulaire demande les graines au serveur et les ajoute au brouillon local sous `roundSeeds`.
- Lorsqu'un brouillon de même saison contient déjà des graines, elles sont renvoyées dans `existing_seeds` et restent inchangées.
- La restauration d'un brouillon réaffiche les graines et leur provenance. Le changement de nom de saison produit une nouvelle série déterministe, sans écraser les graines du brouillon précédent.
- Cette étape ne remplit aucun autre champ V117 et ne débloque pas le lancement de simulation.
- Test HTTP de la page : présence du contrôle de prévisualisation, appel API, persistance/restauration du brouillon et conservation des graines.
