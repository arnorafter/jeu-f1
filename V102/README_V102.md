# V102 — Safety Car pilotée en direct par un plan V98

V102 relie un plan explicite `SafetyCarPlanV98` au moteur événementiel V101.
Le plan est validé avant simulation, puis évalué à chaque frontière de tour.
L'état actif est transmis à V101, qui le répercute sur les décisions pilotes
V51 et les conditions physiques de tour V40.

## Contrat
- La séquence du plan V98 doit correspondre exactement à `config.safety_car_laps`.
- La neutralisation est active de `deploy_lap` jusqu'au tour précédant
  `restart_lap` ; le tour de restart est inactif.
- Les actions DEPLOY, FORM_QUEUE_AND_RELEASE_LAPPED_CARS, CALL_IN et RESTART
  sont conservées dans une trace horodatée par numéro de tour.
- Sans plan, V101 conserve son comportement statique ou sans événement.
- Aucun coefficient, règlement sportif ou seuil validé n'est modifié.

## Limites explicites
Cette version ne simule pas encore la vitesse propre d'une Safety Car, la
compression spatiale du peloton, le dépassement géométrique ou le réordonnancement
physique au restart. Elle prouve le raccordement live du plan à la boucle de
simulation et aux effets booléens déjà existants dans V40/V51.

## Tests
`python -m pytest -q V102/test_f1_safety_car_live_plan_v102.py`

La régression GitHub Actions globale inclut V102.
