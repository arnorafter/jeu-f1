# V133 — API de consultation du chronométrage détaillé

Ajoute `GET /api/new-game/base-chrono-detailed` sans démarrer de simulation.

- Sans filtre : les 18 lignes neutres par portions, dont 16 chronos ancrés et 2 lignes géométriques en attente.
- `?team=Ferrari` : 18 lignes détaillées après correction voiture V120 ; les deux chronos sans ancre restent nuls.
- `?gp=Monza` : chrono de base détaillé et résultats des six écuries.
- `?gp=Monza&team=Ferrari` : une écurie sur un GP.
- Les circuits sans ancre qualification 2024 restent refusés pour le calcul de temps.


## Couverture des 18 circuits — V269

- Sans filtre : 18 lignes de circuit, dont 16 chronos ancrés et 2 géométries
  intégrées avec chrono en attente.
- `?team=Ferrari` : 18 lignes pour l'écurie, avec 16 chronos calculés et
  Hockenheim/Nürburgring explicitement non chronométrés faute d'ancre approuvée.
- `?gp=Hockenheim` ou `?gp=Nürburgring` : géométrie complète et six lignes
  écurie ; les temps de base et après voiture restent nuls.
- Les 1 350 portions couvrent toujours exactement les 18 circuits.
- Les références historiques de qualification 2019/2020 ne sont pas
  converties en calibration moteur ou chrono de production.
- Aucun lancement de simulation.
