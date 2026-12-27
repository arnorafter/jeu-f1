# V133 — API de consultation du chronométrage détaillé

Ajoute `GET /api/new-game/base-chrono-detailed` sans démarrer de simulation.

- Sans filtre : les 18 lignes neutres par portions, dont 18 chronos ancrés.
- `?team=Ferrari` : 18 lignes détaillées après correction voiture V120 ; les deux ancres allemandes sont identifiées par leur saison et leur source.
- `?gp=Monza` : chrono de base détaillé et résultats des six écuries.
- `?gp=Monza&team=Ferrari` : une écurie sur un GP.
- Les 18 circuits disposent d'une ancre de chrono ; Hockenheim et Nürburgring utilisent des références Q2 officielles 2018 et 2020.


## Couverture des 18 circuits — V269

- Sans filtre : 18 lignes de circuit, avec 18 chronos calculés.
- `?team=Ferrari` : 18 lignes pour l'écurie, avec 18 chronos calculés ; les années d'ancre sont disponibles dans chaque ligne.
- `?gp=Hockenheim` ou `?gp=Nürburgring` : géométrie, chrono détaillé et six chronos après voiture sont fournis, avec provenance Q2.
- Les 1 350 portions couvrent toujours exactement les 18 circuits.
- Les références Q2 officielles 2018/2020 sont utilisées uniquement comme ancres de chrono de base des deux circuits allemands ; aucune télémétrie ni calibration équipe/pilote n'en est déduite.
- Aucun lancement de simulation.


V270 : Hockenheim est ancré sur Q2 2019 (72,149 s) et Nürburgring sur Q2 2020 (85,390 s). L'API expose `anchor_source_year`, `anchor_session` et `anchor_source_url` ; les deux lignes sont pleinement calculables.
