# V183.1 — matrice de préparation recalculée sur les références sèches exactes

V183.1 remplace l'état provisoire V183 pour les décisions de préparation. La collecte V180.1 sélectionne exactement les six couples pilote/tour validés dans V140, vérifie les durées à 0,001 s et ne substitue aucun tour. L'artefact brut est le run 52168314566.

## Résultat recalculé
- 18/18 circuits restent dans l'inventaire officiel.
- V181.1 : 13 circuits, 78 tours, 78/78 valides ; 23 581 échantillons car_data et 24 104 positions GPS.
- V182.1 : 12 circuits avec géométrie détaillée évaluée ; 10 PASS, 2 REJECT ; Imola reste exclu (84 points). Monza entre dans l'évaluation et passe.
- **10 candidats / 60 tours** franchissent les deux portes de qualité.
- Abu Dhabi et Zandvoort restent rejetés sur la géométrie V182.1 actuelle. V184 a évalué une autre géométrie TUMFTM de Zandvoort, mais son écart de longueur de 1,35 % la laisse conditionnelle, donc non candidate.
- Cinq circuits n'ont pas de télémétrie de qualification 2024 : Silverstone, Spa, Bahreïn, Hockenheim et Nürburgring. Les ancres Q2 allemandes restent distinctes de toute télémétrie 2024.

## Pourquoi le recalcul était nécessaire
L'ancien artefact V180 avait une sélection de tours incorrecte pour le Brésil (0/6 correspondances exactes) et le Canada (3/6). V180.1 corrige cette provenance : les 13 circuits ont six tours exactement conformes à V140. Les anciens résultats V181/V182/V183 restent conservés comme historique, mais V183.1 est la matrice de préparation à utiliser.

« Candidat » reste un prérequis, pas une calibration terminée. Il faut encore mesurer la couverture après projection dense car_data/GPS/portions et vérifier la stabilité inter-pilotes. Aucune chrono, vitesse provisoire V132, coefficient, note pilote ou règle sportive n'a changé.
