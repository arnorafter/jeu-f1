# V89 — transition de libération des retardataires

## Objectif
V89 complète l'adaptateur V86/V87 en exposant explicitement la transition `release_lapped_cars`. La décision reste un paramètre booléen explicite du directeur de course : le code ne décide pas seul de libérer les retardataires.

## Contrat
- Accepte des snapshots avec compteurs de tours individuels.
- Valide les identifiants, les compteurs et les temps cumulés.
- N'autorise la transition que lorsque la file est constituée.
- Conserve l'ordre calculé par le contrôleur V87 et n'autorise pas les dépassements pendant la phase de libération.
- Ne crée aucune distance spatiale, vitesse de Safety Car, donnée de retraite ou procédure VSC.

## Tests
5 tests V89 réussis ; inclus dans la régression GitHub Actions V86–V90, soit 32 tests réussis au total.

## Limite restante
Le moteur V86 produit encore un numéro de tour commun aux 18 voitures. Le pont V89 sait traiter des compteurs individuels, mais le moteur ne les fournit pas encore. La libération de retardataires n'est donc pas considérée comme intégrée bout en bout.
Aucune règle, valeur ou coefficient validé n'est modifié.
