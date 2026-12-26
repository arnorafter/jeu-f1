# V209 — ordre observé des premiers mouvements

## Apport fonctionnel
V209 complète l'enregistreur V208 en calculant, pour les 18 voitures, le rang chronologique du premier mouvement effectivement fourni. Les timestamps identiques partagent le même rang (classement de compétition : 1, 1, 3). Une mesure absente reste sans rang.

## Ce que le résultat signifie
Il s'agit uniquement de l'ordre des mouvements horodatés. Ce n'est ni un classement sur la piste, ni un gain de places, ni une mesure du franchissement de la ligne. Le module conserve séparément la détection d'une anticipation stricte déjà produite par V207.

## Limites conservées volontairement
- Pas de seuil de réaction tardive ni de qualité d'envol.
- Pas de simulation physique du tour de formation.
- Pas de pénalité, bonus, incident aléatoire ou probabilité ajoutés.
- Aucune position après le départ n'est déduite des timestamps de premier mouvement.
- La séquence des cinq feux et la grille restent validées par V208/V187.

Les critères manquants doivent être retrouvés dans la spécification approuvée ou validés explicitement avant de pouvoir classer un envol comme bon ou mauvais.

## Tests
`PYTHONPATH=V187:V207:V208:V209 python -m pytest -q V209/test_f1_start_movement_order_v209.py V208/test_f1_start_event_recorder_strict_v208.py V207/test_f1_start_event_recorder_v207.py V187/test_f1_starting_grid_v187.py`
