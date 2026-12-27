# V262 — détail vérifiable des temps d'arrêt au stand

## Livraison

L'écran de Grand Prix affiche maintenant, pour chaque arrêt du pilote joueur, les deux composantes chronométriques réellement enregistrées par le moteur V101 :

- perte de temps dans la voie des stands ;
- durée du changement de pneus ;
- perte totale, égale à la somme des deux composantes.

Le composé précédent, le composé monté et le tour de l'arrêt sont également affichés. Les valeurs proviennent directement de chaque événement de stand V101 ; aucun temps moyen ou temps fictif n'est ajouté.

## Préservation des règles

La séparation entre temps de voie des stands et temps de changement de pneus est conservée. Aucun coefficient, barème, durée, stratégie ou paramètre sportif validé n'est modifié.

## Tests

Le test de session réelle à 18 voitures vérifie qu'un arrêt planifié au tour 2 est visible dans l'état final, que la perte voie des stands reste égale à la valeur de configuration, que le changement de pneus est positif et que la perte totale correspond à la somme des deux durées.

Commande de régression ciblée :

`python -m pytest -q V260/test_live_lap_control_v260.py V261/test_live_race_session_v261.py V111/test_f1_web_service_v111.py`

La validation effective est celle du workflow GitHub Actions déclenché sur cette branche.


# V262 — contrat de confidentialité des essais libres

Cette brique additive formalise les décisions validées pour chacune des trois séances :

- avant la séance, choix d'un programme **course** ou **qualification** ;
- carburant embarqué choisi parmi **10 %, 25 %, 50 % et 100 %** ;
- composé visible de tous : tendre, medium, dur, intermédiaire ou pluie ;
- classement public complet des **18 pilotes** après la séance, chronos croissants ; les pilotes sans temps restent présents en fin de classement ;
- programme et carburant sont des données privées et ne sont jamais projetés dans le classement concurrent.

## Portée exacte

V262 fournit et teste le contrat de validation/projection des données. Il ne simule pas encore les tours d'essais et ne fabrique aucun chrono : aucun coefficient de carburant, d'orientation de programme ou de pneus n'est ajouté sans calibration validée. Le branchement à une véritable boucle de séance et à l'écran reste le raccordement suivant.

## Test ciblé

`python -m unittest V262.test_free_practice_contract_v262 -v`


## Raccordement effectif au moteur d'essais libres

Le contrat de confidentialité n'est plus isolé : V266 appelle maintenant le validateur V262 pour les choix de séance (programme, carburant, composé) et réutilise sa projection publique canonique pour le classement complet, en réattachant les secteurs sans exposer les choix privés. V267 exécute les trois séances avec le moteur physique. Le contrat V262 demeure l'autorité de validation et de confidentialité ; il n'ajoute aucun coefficient de performance.
