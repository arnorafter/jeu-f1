# V237 — moteur de malus des réglages

V237 implémente la règle validée dans `SPECIFICATIONS/REGLAGES_ESSAIS_LIBRES_REFERENCE.md` :

`malus par tour = 0,00526316 × somme des écarts absolus des huit réglages`.

Le module reçoit les huit réglages choisis et les huit optima cachés déjà résolus par le système appelant. Il vérifie les huit paramètres officiels, les valeurs entières de 0 à 100 et le type de séance (qualification ou course). Il ne tente pas de deviner les optima, ne révèle aucune cible ni aucun écart par paramètre et ne modifie aucun coefficient.

**Limite d'intégration explicite :** les référentiels V238/V239/V240 actuellement archivés portent `ALL_SESSIONS`. La spécification exige des cibles distinctes qualification/course. Le branchement au service joueur doit attendre la résolution de ces deux jeux de cibles, sans inventer de valeurs. V237 fournit le moteur de calcul testable, pas un faux raccordement au moteur de course.

## Tests

`PYTHONPATH=. python -m unittest V237.test_setup_penalty_engine_v237 -v`


---

# V237 — contrat sûr des optima de réglage et du malus

V237 prépare le raccordement des optima cachés aux essais libres et aux séances de Grand Prix, sans inventer de valeurs cibles.

## Règles appliquées
- Une cible n'est consommable que si son statut vaut explicitement `APPROVED`.
- Chaque preuve doit porter le GP, la séance, le paramètre, la valeur, l'unité, la source et sa date.
- Le GP, la séance et le paramètre doivent correspondre exactement au contexte courant.
- Les recommandations géométriques provisoires V229, les diagnostics et les valeurs non approuvées sont refusés.
- Les valeurs optimales ne sont jamais renvoyées dans le résultat public.
- Le malus utilise le coefficient validé **0,00526316 seconde par point d'écart**.
- Les valeurs booléennes, non numériques, NaN et infinies sont refusées.
- Les doublons et les paramètres sans cible approuvée sont refusés.

## Limite de cette livraison
Aucun registre d'optima approuvés par GP/séance n'a été trouvé dans les données V229/V236 consultées. V237 ne crée donc aucune cible et ne branche pas encore ce calcul à la course. Il fournit le contrat testable qui permettra ce raccordement dès que les preuves approuvées seront présentes.

## Test
`python -m unittest V237.test_setup_optimum_penalty_v237 -v`

Aucune règle sportive, note, pondération, calibration existante, donnée V229 ou version antérieure n'est modifiée.
