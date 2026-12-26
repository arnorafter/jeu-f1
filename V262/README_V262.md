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
