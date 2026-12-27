# V269 — prévalidation des réglages des trois séances

## Correction
Avant cette livraison, les choix de pneus et l'ancre chronométrique du circuit étaient prévalidés avant la physique, mais les 24 valeurs de réglage (8 paramètres × 3 séances) n'étaient validées qu'au moment de chaque requête de simulation. Une valeur invalide en troisième séance pouvait donc faire exécuter inutilement les deux premières simulations.

V269 vérifie désormais les huit valeurs de chacune des trois séances avant toute requête de simulation. Chaque valeur doit être un entier compris entre 0 et 100. En cas d'erreur, aucune simulation physique n'est appelée et aucun classement n'est publié.

## Conservation des règles
- L'échelle complète 0–100 est conservée.
- Aucun optimum, coefficient, chrono ou paramètre sportif n'est modifié.
- Les pneus intermédiaires/pluie restent bloqués tant que leur modèle physique n'est pas intégré.
- Hockenheim et Nürburgring restent au calendrier, avec simulation bloquée faute d'ancre approuvée.
- La publication atomique des trois classements V268 est conservée.

## Fichiers
- `V113/new_game.html` : prévalidation des trois ensembles de réglages.
- `V267/test_free_practice_simulator_v267.py` : test de l'ordre des contrôles avant les appels API.

## Validation
Le workflow V86 inclut déjà le test V267. La CI doit confirmer le nouveau test sur cette branche ; aucun résultat n'est présumé avant la fin du run.
