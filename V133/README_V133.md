# V133 — API de consultation du chronométrage détaillé

Ajoute `GET /api/new-game/base-chrono-detailed` sans démarrer de simulation.

- Sans filtre : les 16 chronos neutres par portions.
- `?team=Ferrari` : les 16 chronos détaillés après correction voiture V120.
- `?gp=Monza` : chrono de base détaillé et résultats des six écuries.
- `?gp=Monza&team=Ferrari` : une écurie sur un GP.
- Les circuits sans ancre qualification 2024 restent refusés pour le calcul de temps.
