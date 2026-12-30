# V321 — lancement pluvieux depuis les entrées V119

V321 raccorde les entrées complètes du nouveau championnat au moteur pluvieux, sans contourner les validations existantes. Le numéro V301 reste réservé à la comparaison appariée de pluie déjà présente sur la branche V295.

## Chaîne d'exécution
1. Le service V111 vérifie d'abord le verrou de préparation V302/V118. Si le jeu n'est pas prêt, l'API renvoie HTTP 423 et aucune simulation ni publication n'est démarrée.
2. V119 prépare les plans réels à partir du payload complet : 18 pilotes, 18 GP dans l'ordre officiel, réglages joueur, stratégies pneus slick, carburant et graines.
3. Le scénario météo V292 est généré de manière déterministe à partir du circuit et de la seed du plan.
4. Le joueur/service fournit une intensité de pluie explicite unique (0 à 1). Elle s'applique uniquement aux GP dont la timeline V292 contient de la pluie ; aucune intensité n'est déduite de l'humidité de piste.
5. V295 transmet la pluie tour par tour à V294/V40, conserve les résultats et le championnat V95/V96 et respecte l'ajusteur V103/V289.
6. V296 publie le dashboard JSON au schéma V104, de façon atomique et sans écraser un championnat existant.

## API
POST /api/new-game/run-rain-season

Le corps contient le payload V119 complet, plus rain_intensity (nombre explicite entre 0 et 1) et rain_override (null/true/false). Le verrou global reste obligatoire. L'interface n'affiche pas de bouton de lancement tant que la readiness n'est pas ouverte.

## Tests
- V321 teste le passage des plans préparés V119 vers V295/V296.
- Les tests HTTP V111 couvrent le refus HTTP 423 et l'appel V321 uniquement après ouverture simulée du verrou.
- V295 teste que l'ajusteur de saison ne voit que les résultats déjà terminés.
