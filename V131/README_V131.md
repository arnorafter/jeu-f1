# V131 — API de consultation des chronos de base

Ajoute `GET /api/new-game/base-chrono` sans lancer de simulation.

- Sans filtre : les 16 chronos de base par circuit et les deux circuits sans ancre.
- `?gp=Monza` : chrono de base et six chronos après correction moteur/châssis V120.
- `?gp=Monza&team=Ferrari` : résultat d'une seule écurie.
- `team` sans `gp`, GP inconnu ou GP sans ancre : rejet explicite.

Le calcul reste en lecture seule. Aucun réglage ni pilote n'est appliqué par cette API.
