# V311 — réconciliation V177 / V178 / V183

## Décision de raccordement

V311 fixe un **contrat commun de comparaison** sans réécrire les mesures historiques.

- V177 reste la référence historique stricte : freinage fort/moyen au seuil gelé de 22,222222 m/s² ; virages selon les classes géométriques ; zones d'accélération étroites héritées de V174. Sa sortie de virage est notoirement trop restrictive à Silverstone (15,967 m sur six tours).
- V178 devient le **contrat large de référence pour les essais comparatifs** : sortie de virage = accélération positive, accélérateur moyen ≥60 %, dans les 250 m suivant une portion de virage lent (rayon <80 m) ; relance = accélération positive, accélérateur ≥95 %, dans les 120 m suivant une portion de virage moyen (rayon 80–250 m).
- V183 broad est la tentative de reproduction de ce contrat sur neuf circuits. Elle n'est pas déclarée conforme tant que les volumes ne reproduisent pas V178.

## Périmètre de comparaison

Trois circuits sont communs aux résultats V178 et V183 : Canada, Japon, Autriche. Les six volumes sont comparés séparément, soit 18 comparaisons. Les valeurs V178 sont reprises sans modification du manifeste de référence ; les valeurs V183 broad sont reprises sans modification du manifeste exploratoire. Les deltas sont calculés par V311, sans arrondi de la donnée source au-delà de la précision déjà publiée.

## Diagnostic

Le contrat est désormais explicite et commun au niveau de la définition écrite. **Les résultats ne concordent pas encore au niveau numérique.** V178 donne zéro sortie de virage au Canada et au Japon ; V183 broad en donne respectivement 2 774,2 m et 3 833,2 m. Les relances diffèrent également. Les freinages et virages présentent aussi des écarts, ce qui indique que la divergence ne se limite pas aux seuils d'accélération : fenêtres temporelles, projection GPS, partage des intervalles et priorité d'allocation doivent être rejoués sur les mêmes données brutes.

## Règle de gouvernance

Aucun volume V183 n'est promu en remplacement de V178. Aucun zéro V178 n'est imputé. Aucun facteur de normalisation n'est appliqué. Les notes des 18 pilotes, les coefficients V4, les règles de jeu et les archives V177/V178/V183 restent inchangés. V311 est un registre d'écarts reproductible, pas un calcul de secondes pilote.

## Limite technique et suite

Le dépôt conserve les validateurs V177/V178, pas le générateur historique ayant produit leurs manifestes. V183 conserve son prototype de recalcul mais ne reproduit pas V178. La suite nécessaire est un replay intervalle par intervalle à partir de l'artefact brut V180 et du classeur géométrique identifiés dans V183, avec journalisation des fenêtres, positions GPS projetées, portions traversées et catégorie gagnante selon la priorité. Chaque catégorie devra retomber sur les volumes V178 avant que V183 soit déclaré concordant.

## Test

`python -m unittest V311/test_v177_v178_v183_reconciliation_v311.py -v`
