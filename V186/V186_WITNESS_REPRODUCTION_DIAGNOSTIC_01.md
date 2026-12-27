# V186 — diagnostic du premier calcul indépendant sur les 18 tours témoins

Statut : **EXPLORATOIRE — NE PAS UTILISER COMME VOLUMES VALIDÉS**

Ce diagnostic utilise les 18 tours exacts identifiés dans `V186_SOURCE_RECONCILIATION_18_REFERENCE_LAPS.md`. Il applique un premier pipeline indépendant : alignement GPS/centerline, projection sur segments, abscisse curviligne, interpolation GPS vers car_data, fenêtres centrées d'environ une seconde, puis découpage des intervalles sur les portions successives.

## Résultat de comparaison

Distances cumulées sur les six tours de chaque circuit (mètres) :

| Circuit | Caractéristique | V178 référence | Prototype | Écart |
|---|---|---:|---:|---:|
| Canada | Freinage fort | 2 136,4 | 1 771,1 | -365,3 |
| Canada | Freinage moyen | 1 833,7 | 2 594,1 | +760,5 |
| Canada | Virage rapide | 5 355,6 | 5 317,6 | -38,0 |
| Canada | Virage lent | 2 268,7 | 2 185,0 | -83,7 |
| Canada | Sortie de virage | 0,0 | 4 516,1 | +4 516,1 |
| Canada | Relance | 5 984,7 | 32,1 | -5 952,6 |
| Japon | Freinage fort | 763,0 | 839,4 | +76,4 |
| Japon | Freinage moyen | 2 851,0 | 3 298,0 | +447,0 |
| Japon | Virage rapide | 7 373,4 | 7 364,9 | -8,5 |
| Japon | Virage lent | 2 733,9 | 2 737,3 | +3,4 |
| Japon | Sortie de virage | 0,0 | 2 941,3 | +2 941,3 |
| Japon | Relance | 3 575,7 | 582,6 | -2 993,0 |
| Autriche | Freinage fort | 1 223,2 | 1 342,8 | +119,7 |
| Autriche | Freinage moyen | 1 948,2 | 2 360,4 | +412,2 |
| Autriche | Virage rapide | 4 843,1 | 4 757,3 | -85,8 |
| Autriche | Virage lent | 2 153,5 | 2 115,6 | -37,9 |
| Autriche | Sortie de virage | 1 333,8 | 3 239,2 | +1 905,4 |
| Autriche | Relance | 5 029,7 | 360,2 | -4 669,6 |

## Ce que le diagnostic apprend

1. **Les deux catégories de virage sont déjà très proches** : les écarts sont inférieurs à 2 % au Japon et en Autriche ; Canada est à -0,7 % en virage rapide et -3,7 % en virage lent. L'association géométrie/abscisse curviligne et la répartition des distances sont donc une base prometteuse.
2. **Le freinage n'est pas encore reproduit** : la somme fort + moyen reste relativement proche, mais la frontière entre les deux classes et/ou le lissage de la décélération diffère. Il faut reconstruire le lissage et le test brake-active exacts avant de toucher au seuil gelé.
3. **Les deux catégories d'accélération sont très loin des références** : le prototype produit de la sortie de virage au Canada et au Japon alors que V178 en rapporte zéro ; il sous-estime fortement les relances. La règle de construction des zones et leur priorité doivent être reprises, sans ajuster artificiellement les volumes.

## Hypothèses encore à isoler

- Le lissage de vitesse/décélération : moyenne de fenêtre vs pente de régression temporelle vs autre méthode.
- La définition temporelle du frein actif et l'association de la fenêtre au bon intervalle.
- Le mapping exact des portions de rayon 80–250 m : elles servent d'ancrage à la relance, mais leur traitement comme portion non classée doit être testé.
- La condition géométrique supplémentaire des zones d'accélération et le point de départ des 250 m / 120 m.
- Le découpage d'un intervalle traversant une frontière de portion et l'échantillon auquel associer les signaux.

Aucune correction de seuil n'est autorisée par ce diagnostic. Le seuil 22,222222 m/s² reste gelé ; les règles V178 restent les références, et les volumes prototype ne les remplacent pas.

## Décision

Le pipeline n'est pas validé. La suite consiste à isoler chaque étape sur les mêmes 18 tours et à conserver un tableau d'écarts par circuit et par catégorie. Aucun calcul pilote, aucune modification V4 et aucune caractéristique Qualifications.
