# V237 — moteur de malus des réglages

V237 implémente la règle validée dans `SPECIFICATIONS/REGLAGES_ESSAIS_LIBRES_REFERENCE.md` :

`malus par tour = 0,00526316 × somme des écarts absolus des huit réglages`.

Le module reçoit les huit réglages choisis et les huit optima cachés déjà résolus par le système appelant. Il vérifie les huit paramètres officiels, les valeurs entières de 0 à 100 et le type de séance (qualification ou course). Il ne tente pas de deviner les optima, ne révèle aucune cible ni aucun écart par paramètre et ne modifie aucun coefficient.

**Limite d'intégration explicite :** les référentiels V238/V239/V240 actuellement archivés portent `ALL_SESSIONS`. La spécification exige des cibles distinctes qualification/course. Le branchement au service joueur doit attendre la résolution de ces deux jeux de cibles, sans inventer de valeurs. V237 fournit le moteur de calcul testable, pas un faux raccordement au moteur de course.

## Tests

`PYTHONPATH=. python -m unittest V237.test_setup_penalty_engine_v237 -v`
