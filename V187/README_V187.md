# V187 — construction contrôlée de la grille de départ

## Livré
- Transfert strict de l'ordre final de qualification vers 18 emplacements de grille.
- Contrôle des positions 1 à 18, des identifiants uniques et de la présence exacte des 18 voitures attendues.
- L'ordre source est conservé sans re-tri ni règle de départ implicite.

## Limites explicites
Cette livraison couvre la formation de grille (première sous-partie de la tâche « Départ de course et grille »). Elle ne simule pas le tour de formation, les feux, le temps de réaction, l'envol ni les incidents de départ : les paramètres et séquences détaillés ne sont pas présents dans la spécification disponible. Aucun seuil, bonus, pénalité ou aléa de départ n'est inventé.

## Tests
`PYTHONPATH=V187 python -m pytest -q V187/test_f1_starting_grid_v187.py`

## Gouvernance
Version additive. Aucun moteur historique, règle sportive, coefficient, profil pilote ou paramètre voiture n'est modifié.
