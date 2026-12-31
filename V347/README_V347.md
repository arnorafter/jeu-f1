# V347 — audit comparatif de la matrice météo

V347 exploite les 72 scénarios déterministes V346 (18 GP × quatre profils) et produit un relevé vérifiable par cas et par profil : tours de pluie, pic et niveau d'eau retenue final, transitions de classement exploratoire des gommes et taux d'alignement diagnostique avec les fenêtres V255.

L'alignement V46/V255 n'est **pas** une mesure de précision : les deux couches reposent sur des définitions et des échelles différentes. Les moyennes et extrêmes sont des indicateurs de comparaison, pas des critères permettant de choisir un pneu en course.

## Garde-fous
- V46 reste exploratoire ; aucun coefficient n'est promu.
- Les fenêtres V255 sont inchangées.
- Aucun delta chronométrique, usure, arrêt au stand, choix de composé ou effet de performance de production n'est calculé.
- Le moteur de course n'est pas modifié.
- Aucun incident ou Safety Car n'est traité.

## Test
`python -m unittest V347.test_wet_weather_matrix_audit_v347 -v`

La validation CI exécute V347 après V346 dans le workflow météo.
