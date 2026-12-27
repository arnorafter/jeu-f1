# V186 — sonde télémétrique des fenêtres d'accélération (diagnostic 10)

Date : 22/12/2026
Périmètre : 18 tours témoins V178, Canada/Japon/Autriche, six tours par circuit.
Sources : archive brute OpenF1 V180 (18/18 paires pilote/tour retrouvées) et classeur géométrique v1.3.

## Test exécuté

- Reprise de l'alignement rigide 2D ICP V182, sans ajustement d'échelle ; GPS x/y multiplié par 0,1 m.
- Projection des points GPS sur la polyligne géométrique, puis interpolation de la distance curviligne aux horodatages car_data.
- Distances d'intervalle calculées par vitesse moyenne × durée, gaps >0,75 s exclus.
- Accélération calculée par gradient numérique de la vitesse réelle (m/s), puis moyenne glissante centrée temporelle d'une seconde.
- Fenêtre candidate « sortie » : 250 m après ancre lente (rayon médian <80 m).
- Fenêtre candidate « relance » : 120 m après ancre moyenne (80–250 m).
- Deux interprétations de l'ancre comparées : début de portion et fin de portion.
- Conditions télémétriques exploratoires : accélération lissée >0 ; throttle moyen d'intervalle ≥60 % (sortie) ou ≥95 % (relance).
- Aucun seuil V178 n'a été changé.

## Résultats agrégés sur les six tours de chaque circuit

| Circuit | Ancre | Sortie éligible | Relance éligible | Intersection |
|---|---|---:|---:|---:|
| Canada | Fin | 10 192,5 m | 7 882,4 m | 7 530,1 m |
| Canada | Début | 9 598,7 m | 7 205,2 m | 6 644,7 m |
| Japon | Fin | 10 061,9 m | 9 579,4 m | 5 598,0 m |
| Japon | Début | 8 765,9 m | 8 753,5 m | 5 483,2 m |
| Autriche | Fin | 8 882,7 m | 7 763,7 m | 6 540,6 m |
| Autriche | Début | 8 859,5 m | 6 891,2 m | 6 288,3 m |

Données détaillées : `V186/V186_ACCELERATION_INTERVAL_PROBE_10.csv`.

## Conclusion — échec de reproduction, pas une validation

Les références V178 indiquent zéro mètre de sortie de virage au Canada et au Japon. Cette sonde donne plusieurs kilomètres éligibles. Les fenêtres candidates et la dérivée de vitesse employées ici ne reproduisent donc pas la classification V178.

Le résultat ne doit pas être interprété comme une nouvelle mesure du volume réel : il révèle un écart de reconstruction. Les causes encore à isoler sont :
1. l'identité exacte des portions d'ancrage et leur chaînage (ancre la plus proche vs ancre précédente dans l'ordre de parcours) ;
2. la définition exacte du lissage de l'accélération et du throttle moyen ;
3. l'association d'une fenêtre d'ancrage à chaque intervalle traversant les limites de portions ;
4. l'ordre d'allocation entre les deux familles d'accélération, qui n'est pas spécifié sans ambiguïté dans les sources V178 survivantes.

La prochaine itération doit inspecter des événements individuels avec leurs deux ancres et leurs échantillons bruts, avant de recalculer les totaux. Ne pas ajuster les seuils pour faire coller les chiffres.

Aucun volume n'est promu. Aucun score pilote, coefficient V4 ou règle sportive n'est modifié. Le chantier Qualifications reste fermé.
