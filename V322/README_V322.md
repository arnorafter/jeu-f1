# V322 — raccordement de la grille de départ au moteur

V322 relie l'ordre explicite issu de la qualification au moteur de course existant, sans inventer de modèle de départ ni de coefficient de temps.

## Contrat
- Chaque GP peut recevoir `qualifying_order`, liste des 18 noms de pilotes classés après Q2.
- V117 valide l'exhaustivité et l'unicité, mappe les pilotes vers les identifiants de voitures officiels, puis utilise le validateur V187.
- La grille est transportée dans `GrandPrixPlanV103.starting_grid_order`.
- V102 transmet la grille à V101.
- Sur le premier tour uniquement, quand tous les temps écoulés sont égaux, V101 utilise l'ordre de grille pour les positions avant le tour. À partir du tour 2, le classement intermédiaire reste déterminé par les temps écoulés, avec le départage historique par identifiant en cas d'égalité.
- Aucun delta de temps, réaction au départ, pénalité, procédure de formation ou règle de qualification n'est ajouté.

## Compatibilité
Les payloads historiques sans `qualifying_order` conservent le comportement antérieur. Les plans d'ajustement de stratégie ne peuvent pas modifier la grille.

## Tests ajoutés
- liaison V117 → V187 avec ordre de pilotes inversé ;
- conservation de l'ordre interne du roster ;
- rejet d'une grille incomplète ;
- ordre des positions avant le premier tour conforme à la grille ;
- rejet des grilles incomplètes ou dupliquées avant simulation.

Les suites V103 et V117 existantes couvrent l'intégration et la régression.
