# V359 — réconciliation du readiness chronométrique pilote

## Constat

Le readiness V118 déclarait encore la conversion des caractéristiques pilote
en secondes comme manquante, alors que la calibration V318 est approuvée et
figée et que le pont V319 est déjà raccordé aux parcours de simulation V103
et V261.

## Livraison

V359 ajoute un audit explicite de la preuve existante :
- statut utilisateur approuvé et figé de V318 ;
- couverture exacte de 18 pilotes × 18 GP = 324 couples ;
- pont moteur V319 présent ;
- réflexes exclus du calcul chronométrique.

V118 consomme cet audit et classe désormais le champ driver_pace comme available.
Les versions V318 et V319, leurs profils, coefficients, associations et
résultats restent inchangés.

## Limites conservées

Le readiness global reste ready_for_simulation=false. La politique de
génération d'incidents et de décision Safety Car dynamique reste manquante.
Les réglages, la physique pneus intermédiaires/pluie, la géométrie physique et
les autres entrées partielles ne sont pas déclarés terminés.

Aucun coefficient, note, chrono, barème, calendrier, règle sportive, stratégie
ou historique n'est modifié.

## Tests

```bash
PYTHONPATH=V359:V319:V318 python -m unittest discover -s V359 -v
python -m pytest -q V118/test_f1_new_game_readiness_v118.py
```
