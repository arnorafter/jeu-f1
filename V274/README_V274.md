# V274 — calculateur explicite de carburant de course

V274 calcule le carburant nécessaire à une voiture pour un Grand Prix à partir du calcul de consommation déjà utilisé par V91/V40.

## Entrées obligatoires

- Nombre de tours explicite (3 à 200).
- Mode moteur explicite pour chacun des tours (Economy, Normal ou Performance).
- Masse de réserve explicite en kg, fournie par l'appelant.

La consommation est calculée en réutilisant directement `_expected_fuel_burn` de V91, qui s'appuie sur le `PhysicsConfig` V40, la longueur de tour, la charge moteur du circuit, le mode moteur et le facteur de vent météo. Aucun coefficient de consommation n'est recopié ou modifié.

## Limites et gouvernance

- Aucun nombre de tours par GP n'est choisi.
- Aucun mode moteur ni aucune réserve automatique ne sont inventés.
- Le calcul est par voiture et par GP ; il n'est pas encore intégré au contrat V117, qui construit actuellement les voitures avant les plans de manches.
- Le carburant des essais V267 (305 km + deux tours) n'est pas réutilisé.
- Aucun lancement de course n'est déclenché.

## Tests

`python -m unittest V274.test_race_fuel_planner_v274 -v`
