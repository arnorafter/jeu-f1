# V186 — contrôle GPS des 18 tours historiques de freinage

Date : 2026-12-23  
Branche : `v186-reconstructed-six-feature-engine`

## Découverte sur l'échelle des coordonnées

Les coordonnées GPS brutes du classeur OpenF1 ne sont pas directement dans la même échelle numérique que les points du classeur de géométrie. Une transformation d'échelle de 0,1 sur les axes X/Y, suivie de l'alignement rigide ICP déjà utilisé par V186, produit une superposition cohérente. Sans ce facteur, l'erreur est de plusieurs kilomètres ; avec lui, les résidus deviennent de quelques mètres.

Le facteur 0,1 est donc nécessaire empiriquement pour cette source. Son unité physique exacte devra être confirmée par la documentation d'origine du champ OpenF1 avant d'être codée comme convention générale.

## Contrôle effectué

Pour les 18 tours témoins, les points GPS ont été extraits des feuilles brutes correspondantes, limités aux dates, pilotes et fenêtres des tours de référence, puis alignés sur les lignes centrales du classeur géométrique.

| Circuit | Tours | GPS / tour | RMSE ICP | RMSE projection | Distance projetée / tour |
|---|---:|---:|---:|---:|---:|
| Bahreïn | 6/6 | 343–355 | 2,66–2,80 m | 3,22–3,33 m | 5 371,8–5 389,3 m |
| Silverstone | 6/6 | 325–331 | 3,28–3,39 m | 4,12–4,22 m | 5 848,8–5 873,5 m |
| Spa | 6/6 | 422–445 | 2,27–2,33 m | 2,67–2,74 m | 6 953,9–6 996,8 m |

Les 18 trajectoires sont orientées dans le même sens que la ligne centrale. Un seul pas GPS projeté non positif apparaît sur les 18 tours, sur un échantillon de Spa ; il doit être traité comme un point aberrant ou un problème local de projection, sans supprimer le tour entier.

Les distances projetées sont cohérentes avec les longueurs de référence géométriques :
- Bahreïn : écart de −0,63 % à −0,30 % ;
- Silverstone : −0,65 % à −0,23 % ;
- Spa : −0,66 % à −0,05 %.

## Limites

Ce contrôle valide la faisabilité de l'alignement et de la projection GPS sur les 18 tours ; il ne valide pas encore la synchronisation car_data/GPS ni les distances de freinage allouées. Plusieurs tours ont des trous GPS supérieurs à 0,75 s. Ces intervalles doivent rester invalides pour l'interpolation, conformément aux garde-fous V186.

## Prochaine étape

Synchroniser les temps car_data avec les distances curvilignes GPS, appliquer le masque de continuité GPS à 0,75 s, puis recalculer les distances fort/moyen sur les intervalles réellement projetés. Comparer les résultats par tour et circuit aux références V177 avant toute validation de « performance freinage ».
