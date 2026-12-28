# V311 — matrice pilote × Grand Prix (18 × 18)

V311 transforme les 18 profils V304 et les 18 expositions par caractéristique V310 en 324 résultats pilote-GP. Il applique les coefficients V2 comme base de travail et les règles de calcul déjà indiquées par l'utilisateur.

## Règles appliquées
- Note neutre : 75.
- Tous les événements détectés sont appliqués à 100 % ; aucune probabilité ni affinité pilote-circuit.
- Succès d'une note supérieure à 75 : gain, donc delta négatif.
- Évitement/maîtrise sous 75 : perte, donc delta positif.
- Aucun bonus de compensation ou mécanisme supplémentaire.
- Résultat saisonnier : somme directe des 18 deltas GP par pilote. L'objectif est l'écart entre le cumul du meilleur et celui du moins bon pilote, pas la moyenne des pilotes, ni une dispersion circuit par circuit.
- Aucune contrainte de somme des six coefficients n'est imposée par V311.

## Formule diagnostique V2

Pour chaque pilote, GP et caractéristique :

delta = (75 - note) × coefficient_V2 × événements_par_tour

Les six contributions sont additionnées pour le GP, puis les 18 GP sont additionnés pour chaque pilote. Les expositions V310 sont des médianes de mesures télémétriques et restent des diagnostics ; cette formule candidate n'est pas déclarée comme la formule historique exacte.

## Résultat de cette base V2

- 18 pilotes × 18 GP = 324 lignes.
- Cumul le plus favorable : Jenson Button, −4,322210 s.
- Cumul le moins favorable : Kimi Antonelli, +3,330188 s.
- Écart cumulé : 7,652398 s sur les 18 GP.

Ce résultat ne reproduit pas l'ancien spread annoncé de 0,199 s/GP. Il ne faut donc pas présenter ce benchmark historique comme validé. Le classeur original Optimisation_coefficients_v2_18_pilotes_18_circuits.xlsx n'a pas été retrouvé dans la Library ni dans le dépôt ; le rapport V311 ne prétend pas le remplacer.

## Statut
V311 est un diagnostic reproductible pour mesurer la base V2 selon la consigne de cumul direct. Il ne réoptimise pas les coefficients, ne change pas V2, n'intègre rien dans le moteur de production et ne modifie aucune règle sportive. Les résultats restent à examiner avant toute optimisation ultérieure.
