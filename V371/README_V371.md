# V371 — audit d'intégrité du readiness incidents / Safety Car

## Objectif
V371 ajoute un contrôle déterministe du rapport de préparation V354. Il vérifie l'unicité des identifiants, la présence de preuves, la cohérence entre les drapeaux individuels, la liste des blocages et le statut global.

## Limites conservées
- V354 reste la source des exigences et de leur état.
- Aucun taux d'incident, niveau de gravité, conséquence, déclencheur SC, durée ou procédure de relance n'est ajouté.
- Les données historiques V124 restent des éléments de comparaison, pas une politique.
- La Safety Car reste le seul régime ; VSC reste exclue.
- Le contrôle ne lève aucun blocage de production.

## Tests
```bash
PYTHONPATH=V354:V371 python -m unittest discover -s V371 -p 'test_*.py' -v
```
