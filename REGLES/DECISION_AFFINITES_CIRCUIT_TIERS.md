# Décision définitive — affinités pilote/circuit

**Statut : règle unique, définitive et applicable.**

Chaque tour de circuit est divisé en trois tiers égaux. Le bonus ou malus associé à l'affinité du pilote est réparti uniformément entre ces trois tiers. Le temps de chaque tiers reçoit donc exactement un tiers de la valeur par tour.

| Affinité | Effet total par tour | Effet par tiers |
|---|---:|---:|
| Ultra-favori | +0,30 s | +0,10 s |
| Favori | +0,15 s | +0,05 s |
| Neutre | 0 s | 0 s |
| Peu apprécié | -0,15 s | -0,05 s |
| Détesté | -0,30 s | -0,10 s |

Le calcul du tour est la somme des effets des trois tiers.

## Exclusivité de la règle

Cette méthode est la seule règle autorisée pour le calcul des affinités circuit. Toute formule concurrente, conversion ou coefficient fondé sur une distance ou une longueur de circuit est invalide et ne doit pas être utilisé dans le moteur, les tests, les interfaces, les documents de conception ou les nouvelles versions.

Les éventuelles anciennes mentions conservées dans des versions historiques ne constituent pas des règles actives et ne doivent jamais être réintroduites comme mécanisme de calcul.

## Exigences de vérification

- Vérifier que le moteur applique bien un tiers de la valeur par tour à chacun des trois tiers.
- Vérifier que la somme des trois effets restitue exactement le barème par tour.
- Rechercher et éliminer des composants actifs toute formule ou tout paramètre concurrent fondé sur la distance.
- Ajouter des tests couvrant les cinq niveaux d'affinité et les trois tiers.
- Ne pas modifier les associations pilote/circuit ni les valeurs du barème validées.
