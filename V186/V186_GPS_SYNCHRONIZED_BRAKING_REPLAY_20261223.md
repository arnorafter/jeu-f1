# V186 — rejeu freinage synchronisé GPS / car_data

Date : 2026-12-23
Branche : `v186-reconstructed-six-feature-engine`

## Méthode

Rejeu exploratoire des 18 tours témoins (6 Bahreïn, 6 Silverstone, 6 Spa) :
- coordonnées GPS X/Y converties avec le facteur empirique 0,1 puis alignées à la géométrie ;
- abscisse curviligne GPS projetée et synchronisée aux temps car_data ;
- aucune extrapolation ; interpolation autorisée uniquement si l'intervalle GPS d'encadrement est inférieur ou égal à 0,75 s ;
- fenêtre centrée d'environ 1 s, support 0,75–1,25 s, aucun trou car_data interne supérieur à 0,75 s ;
- frein actif si au moins 50 % des échantillons de la fenêtre ont brake > 0 ;
- pente OLS locale de vitesse en m/s ; seuil unique de séparation 22,222222 m/s² ;
- distance de chaque intervalle = delta d'abscisse curviligne GPS, pas vitesse × temps.

## Résultats mesurés

Un des 18 tours de Spa est rejeté : sa projection indépendante contient un pas GPS négatif isolé de −0,654 m. Il n'est pas corrigé artificiellement. Les 17 autres tours passent les contrôles de monotonie.

| Circuit | Freinage fort mesuré | Référence V177 | Écart | Freinage moyen mesuré | Référence V177 | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Bahreïn (6/6) | 1 983,784 m | 2 131,468 m | −6,93 % | 2 677,067 m | 2 539,441 m | +5,42 % |
| Silverstone (6/6) | 761,301 m | 724,039 m | +5,15 % | 2 576,606 m | 2 380,796 m | +8,22 % |
| Spa (5/6) | 1 240,982 m | 1 508,767 m | −17,75 % | 2 696,954 m | 3 459,883 m | −22,05 % |
| **Total (17/18)** | **3 986,067 m** | **4 364,274 m** | **−8,67 %** | **7 950,627 m** | **8 380,120 m** | **−5,13 %** |

## Interprétation

- L'allocation GPS réduit les volumes par rapport au rejeu vitesse × temps ; elle ne reproduit pas encore les références.
- Les écarts sont particulièrement élevés à Spa, et le tour rejeté doit être compris avant toute conclusion.
- Un essai secondaire avec filtre médian 5 points n'améliore pas le résultat global : 3 832,337 m fort et 8 142,171 m moyen sur 17 tours ; il reste exploratoire et n'est pas retenu.
- Les résultats restent dépendants de la reconstruction OLS locale. La formule historique exacte du dérivateur V178 n'est pas encore retrouvée.
- La conversion 0,1 demeure empirique ; l'unité physique brute doit être confirmée séparément.

## Décision

**Performance freinage : NON VALIDÉE.** Aucun coefficient, seuil, note pilote ou mécanisme gelé n'est modifié. Ne pas commencer maîtrise freinage.

## Reproduction

Le script `V186/replay_v177_gps_synchronized_braking.py` accepte les exports JSON car_data et GPS projection et applique les règles de synchronisation et de rejet ci-dessus. Il est diagnostique et ne prétend pas reproduire le générateur historique complet.
