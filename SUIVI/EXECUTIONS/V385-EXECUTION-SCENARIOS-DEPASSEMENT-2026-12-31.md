# V385 — exécution intégrée des scénarios de dépassement

**Date :** 31 décembre 2026 — 22h56 (Europe/Paris)  
**Branche :** `feature/v385-overtake-scenario-runner`  
**Base de travail :** V384 — `eb9521219176c881eeef4c3376c323eade7d274d`

## Travail livré

Ajout d'un orchestrateur non destructif qui exécute chacun des quatre profils V384 dans la chaîne V381 → V380 → V383, puis expose les diagnostics longitudinaux V382 et géométriques V383.

Les scénarios testés sont :
- `inside_pass` : dépassement intérieur ;
- `outside_pass` : dépassement extérieur ;
- `side_by_side` : duel prolongé sans avance suffisante à la sortie ;
- `aborted_attempt` : tentative avortée, avec écart longitudinal hors critère.

Le résultat expose notamment l'erreur maximale de suivi V380, l'écart maximal pendant la phase côte à côte, l'avance mesurée à la sortie, le nombre de paires contrôlées et l'écart latéral final par rapport à la position initiale.

## Vérification

GitHub Actions : [run 53044760863](https://github.com/arnorafter/jeu-f1/actions/runs/53044760863) — **success** sur le commit `277d658179793e78279fe3b79a0e391d815c1572`.

Étapes confirmées réussies :
- tests unitaires V385 ;
- tests de régression V384, V383, V382, V381 et V380 ;
- compilation des modules V377 et V380 à V385.

Les fixtures longitudinales, limites latérales, seuils et rayon d'enveloppe sont des données synthétiques de QA fournies explicitement au test. Elles ne changent aucune règle sportive ni aucun coefficient validé.

## Limites / suite

V385 démontre la composition logicielle et la cohérence des quatre scénarios synthétiques. Cela ne certifie pas encore la position latérale réelle des voitures sur circuit : V380 reste un contrôleur latéral 1D et V383 un dépistage par enveloppes circulaires, sans forme de carrosserie, rotation ni limite de piste.

Prochaine priorité : améliorer et valider la représentation géométrique de la position latérale et des espaces réellement disponibles en virage, avant toute extension vers les incidents ou pénalités. Aucun pourcentage global n'est augmenté sur la seule base de ces tests.
