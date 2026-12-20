# V134 — audit des preuves de calibration télémétrique

V134 est un audit de données, pas une nouvelle physique de course.

- Couverture : 16 circuits télémétriques sur 18 ; 13 avec car_data brut, 3 avec indicateurs agrégés seulement ; Hockenheim et Nürburgring sans télémétrie continue.
- Les corrélations géométrie/mesure disponibles sont faibles : freinage distance r=0,111 (13 circuits), frein actif temps r=-0,028 (16), pleine charge distance r=-0,385 (13).
- Un ajustement global exploratoire de quatre vitesses constantes aux 16 ancres qualification (ancre parfaite = meilleur tour 2024 −1 s) donne RMSE 5,602 s, MAE 5,086 s, erreur maximale 11,019 s. Il est rejeté et n'est pas injecté en production.
- Aucune vitesse de catégorie V132, aucun seuil, coefficient ou règle de jeu n'est modifié.

## Prochaine vraie calibration
Aligner les positions/vitesses GPS de tours qualification valides avec les portions géométriques, filtrer météo/traffic/tyres, calculer des distributions de vitesse par portion et valider sur des circuits laissés de côté. Le rayon seul ne suffit pas à déduire une vitesse ; freinage et traction restent des expositions superposées.
