# V187 — 12 circuits / 72 tours : volumes candidats des six caractéristiques

## Résultat
V187 étend le diagnostic événementiel aux 12 circuits du paquet télémétrique V180, soit 72 tours (six tours par circuit). Les 12 alignements numériques passent le contrôle point-segment ; les RMSE de premier tour sont tous inférieurs à 8 m. Les GeoJSON d'Abu Dhabi, Imola et Zandvoort restent toutefois non officiels et nécessitent une revue indépendante du tracé avant validation définitive (réserve V185).

## Couverture réelle du projet
- **18/18 circuits** disposent désormais d'une base GPS/géométrie alignée : 16 avec données 2024, Hockenheim avec 2018 et Nürburgring avec 2020.
- **7/18** disposent d'une validation événementielle de référence V178.
- **12/18** ont maintenant des volumes candidats V187 calculés à partir des 72 tours V180.
- Après dédoublonnage, 16 circuits ont au moins une analyse événementielle ; Hockenheim et Nürburgring restent à traiter pour les six volumes.
- Les 12 volumes V187 restent diagnostiques, pas validés.

## Alignement et couverture télémétrique

| Circuit | RMSE premier tour | Erreur moyenne projection | P95 max | Intervalles valides |
|---|---:|---:|---:|---:|
| Abu Dhabi | 3.578 m | 2.884 m | 7.955 m | 99.00 % |
| Australia | 6.294 m | 4.036 m | 16.702 m | 97.51 % |
| Austria | 3.897 m | 3.241 m | 7.554 m | 98.99 % |
| Barcelona | 7.077 m | 3.522 m | 19.424 m | 97.54 % |
| Brazil | 3.492 m | 2.807 m | 6.640 m | 98.14 % |
| Canada | 2.561 m | 2.085 m | 5.388 m | 99.14 % |
| China | 4.676 m | 3.563 m | 9.410 m | 99.31 % |
| Imola | 2.529 m | 2.019 m | 4.773 m | 97.02 % |
| Japan | 1.683 m | 1.302 m | 3.559 m | 98.68 % |
| Mexico | 3.933 m | 3.160 m | 8.451 m | 99.25 % |
| Zandvoort | 3.198 m | 2.476 m | 6.568 m | 98.52 % |
| Austin | 3.501 m | 2.713 m | 6.787 m | 98.03 % |

## Deux reconstructions comparées
Le JSON contient les six volumes par circuit dans l'ordre : freinage fort, freinage moyen, virage rapide, virage lent, accélération sortie de virage, relance.

- **V183 broad** : fenêtres moyennes d'accélérateur, frein actif à l'une des deux extrémités, virage moyen non exclu de l'accélération.
- **Interprétation littérale du README V178** : accélérateur moyen sur l'intervalle, frein actif aux deux extrémités, virage moyen exclu des six familles.

Ces deux variantes sont conservées côte à côte pour éviter de présenter une hypothèse comme une règle validée.

## Contrôle contre les références V178

| Circuit | Caractéristique | V178 référence | V183 broad | Lecture V178 |
|---|---|---:|---:|---|
| Canada | Sortie de virage | 0 m | 2 892 m | Écart majeur |
| Canada | Relance | 5 985 m | 3 929 m | Écart majeur |
| Japon | Sortie de virage | 0 m | 4 149 m | Écart majeur |
| Japon | Relance | 3 576 m | 4 176 m | Écart à expliquer |
| Autriche | Sortie de virage | 1 334 m | 2 211 m | Écart majeur |
| Autriche | Relance | 5 030 m | 4 006 m | Écart à expliquer |

Les valeurs complètes, y compris les quatre autres familles et la seconde interprétation, sont dans le rapport JSON.

## Blocage de validation — à ne pas contourner
Le code source exact ayant produit V178 n'a pas été retrouvé dans le dépôt ou la bibliothèque accessible. Les deux sources télémétriques historiques sont identifiées par leur SHA-256 dans le rapport, mais leurs fichiers ne sont pas disponibles dans l'espace de travail actuel. Les volumes candidats ne reproduisent donc pas V178. **Aucune valeur V187 n'est promue dans le classeur de suivi, la formule chronométrique ou les notes des pilotes.**

## Travail restant
1. Retrouver/reconstituer le calcul V178 exact et verrouiller les définitions de freinage et des zones d'accélération.
2. Reproduire les trois circuits témoins Canada/Japon/Autriche sans ajustement artificiel.
3. Valider les 9 autres circuits V180 avec la définition ainsi verrouillée.
4. Traiter les six volumes sur Hockenheim et Nürburgring.
5. Faire la revue indépendante des géométries Abu Dhabi, Imola et Zandvoort.
6. Consolider les 18 circuits avant toute note pilote ou tout passage à « Qualifications ».

## Gouvernance
Aucun score des 18 pilotes du jeu, gain/perte chronométrique, coefficient V4 ou règle sportive n'est modifié. La caractéristique « Qualifications » reste hors périmètre.
