# V345 — matrice de scénarios météo contrôlés

V345 ajoute une matrice de tests déterministes qui compare quatre profils explicitement définis :
- **Averse brève** : pluie modérée pendant une fenêtre courte, puis séchage.
- **Pluie persistante** : pluie modérée pendant une grande partie de la course.
- **Forte pluie** : intensité élevée pendant une fenêtre concentrée.
- **Piste en séchage** : aucune nouvelle pluie, mais eau initialement retenue et séchage explicite.

La matrice couvre les 18 GP officiels, soit 72 cas (18 × 4). Les scénarios sont des entrées contrôlées de recherche et de validation logicielle, pas des probabilités météorologiques réalistes, des prédictions ou des règles de jeu. Les valeurs sont volontairement déclarées dans les profils pour que chaque hypothèse soit visible et modifiable après validation.

V345 réutilise le modèle exploratoire V344. Les coefficients V46 ne sont pas promus en règles, les fenêtres V255 restent inchangées, et aucun delta chronométrique, arrêt au stand, choix de stratégie ou effet de performance en production n'est calculé.

## Tests
`python -m unittest V345.test_wet_weather_scenario_matrix_v345 -v`


## Intégration continue
La suite V345 est exécutée par le workflow GitHub Actions `V343 wet-tyre scenario analysis`, en même temps que V343, V344 et la régression V342. Un résultat n'est considéré validé qu'après succès du job complet.
