# V186 — premier rejeu numérique des 18 tours historiques

Date : 2026-12-23  
Branche : `v186-reconstructed-six-feature-engine`

## Périmètre

À partir des 6 546 échantillons car_data extraits des 18 fenêtres historiques, un premier rejeu exploratoire a été réalisé. Les vitesses ont été converties de km/h en m/s. La décélération a été calculée sur les intervalles successifs, puis la distance de chaque intervalle a été comptée une seule fois. Un intervalle est retenu lorsque le frein est actif sur au moins une de ses deux extrémités. Le classement utilise le seuil inchangé de 22,222222 m/s².

Ce rejeu n'est pas encore la reproduction exacte de V177 : il ne reconstruit pas encore la fenêtre centrée d'environ une seconde, la règle brake-active à 50 % sur la fenêtre, ni la projection GPS et la répartition spatiale historique. Les résultats sont donc des diagnostics de signal, pas des volumes validés.

## Résultats — dérivée brute entre échantillons

| Circuit | Fort calculé | Fort V177 | Moyen calculé | Moyen V177 |
|---|---:|---:|---:|---:|
| Bahreïn | 2 276,672 m | 2 131,468 m | 2 967,429 m | 2 539,441 m |
| Silverstone | 1 023,772 m | 724,039 m | 2 774,058 m | 2 380,796 m |
| Spa | 1 891,060 m | 1 508,767 m | 3 782,762 m | 3 459,883 m |
| **Total** | **5 191,505 m** | **4 364,274 m** | **9 524,249 m** | **8 380,120 m** |

Écart global : fort +18,95 %, moyen +13,65 %.

## Comparaison des lissages exploratoires

| Signal | Fort | Écart fort | Moyen | Écart moyen |
|---|---:|---:|---:|---:|
| Dérivée brute | 5 191,505 m | +18,95 % | 9 524,249 m | +13,65 % |
| Vitesse lissée 3 points | 4 181,846 m | −4,18 % | 11 006,914 m | +31,34 % |
| Vitesse lissée 5 points | 3 212,778 m | −26,39 % | 12 032,441 m | +43,58 % |

Le lissage 3 points rapproche le volume fort mais dégrade fortement le volume moyen. Le signal brut est moins déséquilibré entre les deux classes, mais surestime encore les deux volumes. Aucun des deux ne reproduit les références.

## Décision

- Ne retenir aucun de ces réglages comme formule définitive.
- Ne pas modifier le seuil de 22,222222 m/s².
- Ne pas toucher aux coefficients V4, aux notes des pilotes ni aux systèmes pneus/trafic gelés.
- Ne pas passer à « maîtrise freinage ».

## Prochaine étape technique

Reconstituer exactement la chaîne V177 sur les données brutes : synchronisation, fenêtres temporelles centrées, règle de validité (0,75–1,25 s et aucun trou interne supérieur à 0,75 s), frein actif sur au moins 50 % des échantillons, calcul de décélération, puis allocation de distance sans double comptage. Les écarts devront être détaillés par tour avant toute décision de validation.
