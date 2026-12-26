# V236 — planificateur interactif des essais libres

L'écran « Nouvelle partie » propose maintenant les trois séances d'essais libres. Le joueur choisit un programme par séance parmi les quatre programmes validés :
- Aérodynamique : ailerons avant/arrière, hauteur de caisse.
- Grip mécanique : hauteur de caisse, suspension, différentiel.
- Freinage : répartition du freinage, suspension, hauteur de caisse.
- Vitesse et traction : moteur course, moteur qualification, différentiel.

Le calcul compte les tests de chaque paramètre et applique strictement les largeurs d'information approuvées : 70 points sans test, 30 après un test, 13 après deux, 5 après trois ou plus. Deux informations complémentaires de coéquipiers peuvent être affectées uniquement à deux paramètres non testés ; chacune ramène l'incertitude à 30 points.

Les optima restent cachés. Cette livraison ne calcule aucun malus chronométrique et n'applique pas encore les réglages à la physique de course.

## API

`POST /api/new-game/free-practice/plan` avec `schema_version=1`, trois programmes et zéro ou deux paramètres coéquipiers.

## Tests

`PYTHONPATH=V91:V92:V93:V94:V95:V96:V97:V111:V114:V115:V120:V130:V132:V229:V236 python -m unittest V236.test_free_practice_planner_v236 -v`
