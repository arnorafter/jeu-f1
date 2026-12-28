# V301 — lancement pluvieux depuis les entrées V119

V301 raccorde les entrées complètes du nouveau championnat au moteur pluvieux, sans contourner les validations existantes.

## Chaîne d'exécution
1. Le service V111 vérifie d'abord le verrou de préparation V118. Si le jeu n'est pas prêt, l'API renvoie HTTP 423 et aucune simulation ni publication n'est démarrée.
2. V119 prépare les plans réels à partir du payload complet : 18 pilotes, 18 GP dans l'ordre officiel, réglages joueur, stratégies pneus slick, carburant et graines. Le fournisseur IA pneus reste injecté explicitement lorsque les stratégies joueur sont présentes.
3. Le scénario météo V292 est généré de manière déterministe à partir du circuit et de la seed du plan.
4. Le joueur/service fournit une intensité de pluie explicite unique (0 à 1). Cette intensité est appliquée uniquement aux GP dont la timeline V292 contient de la pluie ; aucune intensité n'est déduite de l'humidité de piste.
5. V295 transmet la pluie tour par tour à V294/V40, conserve les résultats et le championnat V95/V96 et respecte l'ajusteur V103/V289 : il ne peut modifier que les composés de départ et les plans d'arrêts, à partir des seuls GP déjà terminés.
6. V296 publie le dashboard JSON au schéma V104, de façon atomique et sans écraser un championnat existant.

## API
POST /api/new-game/run-rain-season

Le corps doit contenir le payload V119 complet, plus rain_intensity (nombre explicite entre 0 et 1) et rain_override (null pour la météo probabiliste déterministe V292, true pour forcer la pluie, false pour forcer le sec).

Le endpoint est soumis au même verrou V118 que le lancement standard. La route ne crée aucun défaut de course, réglage, carburant, stratégie ou donnée sportive.

## État d'activation
Le raccord API est codé et couvert par tests, mais l'interface ne propose pas encore de bouton de lancement. V118 signale toujours des catégories moteur en développement ; tant que le verrou n'est pas ouvert, le serveur refuse volontairement toute simulation. Les fixtures synthétiques sont réservées aux tests et ne rendent pas le jeu prêt à lancer.

## Tests
- V301 teste le passage des plans préparés V119 vers V295/V296.
- Les tests HTTP V111 couvrent le refus HTTP 423 et l'appel V301 uniquement après ouverture simulée du verrou.
- V295 teste que l'ajusteur de saison ne voit que les résultats déjà terminés.
