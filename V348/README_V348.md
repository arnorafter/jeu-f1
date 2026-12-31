# V348 — scénarios météo aux distances officielles

V348 reprend les quatre profils de recherche V346 et les exécute sur chaque GP avec le nombre de tours de référence issu de V272, au lieu du format court de 12 tours utilisé dans les tests de la matrice V346.

Le résultat couvre toujours 18 GP × quatre profils = 72 cas, mais chaque cas utilise désormais le nombre de tours V272 propre à son GP. La sortie conserve les tours, distances en kilomètres et années de référence V272.

## Portée et limites
- Distances et tours de course de référence issus de V272.
- Scénarios de pluie/séchage contrôlés et déterministes, pas de probabilités météo.
- Modèle V46 de V344 toujours exploratoire.
- Aucun coefficient promu, aucune fenêtre V255 modifiée.
- Aucun calcul de chronos, usure, arrêts, choix final de pneu ou effets de performance.
- Aucun changement au moteur de course de production.

## Tests
`python -m unittest V348.test_official_distance_wet_weather_matrix_v348 -v`
