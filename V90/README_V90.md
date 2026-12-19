# V90 — session de contrôle Safety Car raccordée au résultat V86

## Livré
- Adaptateur de session qui prend un objet `RaceResultV86` et sélectionne le snapshot d'un tour.
- Contrôle strict : exactement 18 voitures et 18 identifiants uniques pour le tour demandé.
- Transitions explicites deploy, formation de file, rentrée de la Safety Car et restart via V87/V88.
- Aucun changement des règles sportives ou des coefficients.

## Tests
- 5 tests V90 réussis.
- Inclus dans la régression GitHub Actions V86–V90 : 32 tests réussis depuis un checkout vierge.
- Le test V90 valide le contrat de session avec un résultat V86 simulé ; il ne prétend pas encore prouver le dédoublage réel des retardataires.

## Limite conservée volontairement
V86 produit actuellement un numéro de tour commun aux 18 voitures. V90 ne prétend donc pas identifier de vrais retardataires. V89 accepte des compteurs individuels, mais il faudra que le moteur de course fournisse ces compteurs depuis son état interne avant de pouvoir tester un dédoublage réel.
