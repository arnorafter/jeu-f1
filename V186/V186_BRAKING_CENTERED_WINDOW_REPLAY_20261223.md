# V186 — rejeu des fenêtres centrées sur les 18 tours historiques

Date : 2026-12-23  
Branche : `v186-reconstructed-six-feature-engine`

## Méthode rejouée

Les 18 fenêtres brutes du classeur OpenF1 ont été relues par circuit et par tour. Pour chaque intervalle car_data :

- fenêtre centrée de 1,0 s autour du milieu de l'intervalle ;
- validité si la fenêtre couvre 0,75 à 1,25 s en tenant compte d'une demi-période aux deux extrémités ;
- rejet si un trou interne dépasse 0,75 s ;
- frein actif si au moins 50 % des échantillons de la fenêtre ont brake > 0 ;
- décélération estimée par pente OLS locale sur vitesse convertie en m/s ;
- seuil de séparation inchangé : 22,222222 m/s² ;
- distance d'intervalle estimée par vitesse moyenne car_data × durée, sans double comptage.

Cette exécution est une reconstruction candidate de la dérivée, car le README V177 décrit la fenêtre et les filtres mais ne conserve pas l'implémentation numérique historique exacte de la dérivée.

## Résultats

| Circuit | Fort calculé | Fort V177 | Écart fort | Moyen calculé | Moyen V177 | Écart moyen |
|---|---:|---:|---:|---:|---:|---:|
| Bahreïn | 2 087,554 m | 2 131,468 m | −2,06 % | 2 613,956 m | 2 539,441 m | +2,93 % |
| Silverstone | 765,672 m | 724,039 m | +5,75 % | 2 602,555 m | 2 380,796 m | +9,31 % |
| Spa | 1 627,930 m | 1 508,767 m | +7,90 % | 3 257,388 m | 3 459,883 m | −5,85 % |
| **Total** | **4 481,156 m** | **4 364,274 m** | **+2,68 %** | **8 473,899 m** | **8 380,120 m** | **+1,12 %** |

Le rapprochement global est encourageant, mais les écarts par circuit montrent que le résultat global masque une dispersion, surtout pour le freinage moyen à Silverstone et Spa. Il ne faut donc pas conclure sur la seule somme des trois circuits.

## Limite importante : distance télémétrique vs allocation spatiale

Les distances ci-dessus sont intégrées à partir de la vitesse car_data et du temps écoulé. Elles ne sont pas encore les distances GPS projetées sur l'abscisse curviligne, découpées aux frontières physiques et allouées avec la priorité V177 freinage → virage → accélération.

Le rapprochement des volumes n'est donc pas une validation complète de la caractéristique. Il démontre toutefois que la chaîne de fenêtres centrées + OLS local peut approcher les références historiques bien mieux que les essais précédents.

## Décision

- Conserver le seuil unique de 22,222222 m/s².
- Conserver l'OLS local comme candidat de signal à confronter à la distance GPS, pas comme formule historique certifiée.
- Ne pas modifier V4, les notes pilotes, les règles sportives ou pneus/trafic.
- Ne pas valider encore « performance freinage » et ne pas passer à « maîtrise freinage ».

## Prochaine vérification

Comparer, pour chacun des 18 tours, la distance car_data intégrée à la distance GPS projetée sur la trajectoire, puis réappliquer les découpes physiques et la priorité d'allocation V177. Les écarts doivent être isolés par tour et par catégorie avant la décision de clôture.
