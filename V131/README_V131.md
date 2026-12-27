# V131 — API de consultation des chronos de base

Ajoute `GET /api/new-game/base-chrono` sans lancer de simulation.

- Sans filtre : les 18 chronos de base des circuits, dont Hockenheim Q2 2019 et Nürburgring Q2 2020.
- `?gp=Monza` : chrono de base et six chronos après correction moteur/châssis V120.
- `?gp=Monza&team=Ferrari` : résultat d'une seule écurie.
- `team` sans `gp`, GP inconnu : rejet explicite. Les 18 GP officiels disposent d'une ancre.

Le calcul reste en lecture seule. Aucun réglage ni pilote n'est appliqué par cette API.
