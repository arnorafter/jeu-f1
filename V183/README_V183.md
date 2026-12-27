# V183 — readiness audit de calibration empirique

V183 croise les résultats validés V181 (qualité des flux OpenF1) et V182 (alignement GPS sur géométrie détaillée), en les rattachant aux 18 circuits et ancres de V130.

## Résultat
- 18/18 circuits conservés dans l’ordre officiel.
- 12 circuits disposent de six tours de référence et passent le contrôle qualité V181.
- 9 circuits passent également le contrôle géométrique V182.
- 9 candidats / 54 tours peuvent entrer dans l’étape suivante : le rapprochement dense car_data ↔ GPS ↔ portions physiques.
- Abu Dhabi et Zandvoort restent rejetés pour la géométrie actuelle.
- Imola reste non évalué en raison d’une géométrie trop grossière.
- Six circuits ne disposent pas de référence télémétrique de qualification 2024 dans la collecte : Silverstone, Monza, Belgique, Bahreïn, Hockenheim et Nürburgring. Les deux circuits allemands conservent leurs ancres chrono Q2 2019/2020 ; cela ne crée pas de données GPS ou car_data 2024.

## Règle de lecture
« Candidat » signifie uniquement que les deux portes de qualité préalables sont franchies. Cela n’affirme pas que la calibration des portions est terminée. Il faut encore valider le rapprochement temporel dense, la couverture effective après exclusion des trous, la conservation du temps et la stabilité des résultats sur les six pilotes.

Aucune chrono, distribution de vitesse V132, coefficient de production, note pilote, règle sportive ou simulation n’a été modifié.


## Contre-audit V184 — géométrie alternative de Zandvoort

Une géométrie TUMFTM plus dense (864 points, V141) a ensuite été testée sur six tours GPS originaux. Elle réduit le RMSE maximal à 4,355 m, avec couverture et direction supérieures à 98 %, mais sa longueur diffère encore de +1,350 % de la référence GeoJSON. Son statut est donc conditionnel, pas PASS. Elle n'est pas promue dans la matrice des 9 candidats tant que la différence de tracé/longueur n'est pas expliquée.
