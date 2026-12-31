# V365 — diagnostic contextuel du segment long d'Imola

Date : 31/12/2026  
Base : V364 fusionnée dans `main`, commit `29b179056f5f6449127f2cef2d371e224b54766b`.

## Résultat

Le segment maximal de la ligne centrale Imola V361 est situé à l'index 54 (indexation à partir de zéro) et mesure **427,28 m**.

| Mesure | Valeur |
|---|---:|
| Segment précédent | 12,63 m |
| Segment étudié | 427,28 m |
| Segment suivant | 5,98 m |
| Écart de cap à l'entrée | 7,96° |
| Écart de cap à la sortie | 23,35° |

Les caps adjacents sont relativement proches du cap du grand segment. Le résultat est **compatible avec une longue portion rectiligne ou faiblement courbe**, mais les seules extrémités ne permettent pas d'exclure une courbure non échantillonnée au milieu du segment.

## Vérification des sources

- Le fichier Imola de `bacinger/f1-circuits` reprend la même géométrie GeoJSON que celle déjà utilisée dans V361 ; ce n'est pas une seconde mesure indépendante.
- Le catalogue README de `TUMFTM/racetrack-database` ne liste pas Imola.
- La carte FIA 2025 confirme le tracé officiel et sa longueur de ligne centrale de 4,909 km, mais elle ne fournit pas une série de coordonnées numériques permettant de certifier la forme de ce segment.

## Décision

- Ne pas considérer les 427,28 m comme une erreur automatique : une longue ligne droite peut légitimement être représentée par un seul segment.
- Ne pas déclarer la rectitude certifiée sur la seule base des caps d'extrémité.
- Ne pas interpoler de nouveaux points, modifier V361 ou inventer des largeurs.
- Conserver V361 comme source non certifiée pour les détails géométriques locaux, jusqu'à obtention d'une source indépendante plus dense ou d'une vérification géospatiale précise.
- V365 est un diagnostic d'audit uniquement ; il ne modifie aucun comportement du moteur.

## Tests

Cinq tests unitaires couvrent la mesure du contexte, le choix du segment maximal, les coordonnées invalides, les segments nuls et l'absence de contexte adjacent.


## Complément de localisation — segment 54

Le calcul de chaînage sur la ligne V361 (coordonnées métriques EPSG:32632) situe le segment 54 entre **2 923,66 m et 3 350,94 m** depuis le point initial, soit de **59,58 % à 68,29 %** de la polyligne (4 907,09 m). Ses extrémités sources WGS84 sont [11.711708, 44.340724] et [11.717065, 44.340749].

La comparaison de cette position et de l'ordre du tracé avec la carte officielle FIA conduit à l'identification la plus probable : **la longue portion d'accélération qui mène vers la Variante Alta, après la zone Acque Minerali**. Ce n'est pas le Tamburello, situé dans la toute première partie du tour après la ligne de départ. Le segment de 427 m semble donc représenter une ligne droite d'approche vers Variante Alta, et non le long gauche historique de Tamburello.

Cette localisation reste une correspondance cartographique à l'échelle du circuit : la carte FIA consultée n'est pas une couche SIG géoréférencée avec points de virage numériques. La forme exacte au milieu du segment n'est donc pas certifiée. **Aucune correction de coordonnées ni interpolation n'est autorisée sur cette seule base.** Références de comparaison : carte FIA 2024 (4,909 km, 19 virages) et carte/description technique officielle de l'Autodromo (liaison Acque Minerali–Variante Alta).
