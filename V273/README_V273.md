# V273 — audit des distances historiques 2024

V273 rapproche les longueurs au tour géométriques V271 des nombres de tours observés dans les courses 2024 de l'archive OpenF1 V123.

## Résultat attendu

- 18 GP présents dans l'ordre officiel.
- 16 GP disposent d'une observation historique 2024.
- Hockenheim et Nürburgring restent sans référence historique 2024.
- La distance historique implicite est calculée à titre de comparaison : longueur au tour × nombre de tours observé.
- Les champs de distance et de tours du jeu restent explicitement à `null`.

## Gouvernance

L'archive V123 est soumise à la politique `historical_reference_only`. V273 ne convertit donc jamais les observations historiques en règle de course, en nombre de tours du jeu ou en carburant initial. Elle ne modifie ni V117, ni les paramètres V40/V41, ni les règles sportives. Aucun lancement de simulation n'est effectué.

Une décision approuvée de politique de distance reste nécessaire avant de renseigner les nombres de tours des 18 GP. Les données manquantes de Hockenheim et Nürburgring ne sont pas inventées.

## Tests

`python -m unittest V273.test_historical_distance_audit_v273 -v`
