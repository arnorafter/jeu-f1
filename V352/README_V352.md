# V352 — calibration climatologique des probabilités de pluie allemandes

V352 documente et teste la calibration des deux profils allemands dans V292. Les probabilités de pluie des autres 16 circuits restent inchangées.

## Calibration

| Circuit | Référence météo | Probabilité humide utilisée | Probabilité sèche |
|---|---|---:|---:|
| Hockenheim | Juillet, référence GP 2019 | 32 % | 68 % |
| Nürburgring | Automne, référence GP 2020 | 27 % | 73 % |

Sources et définitions :
- Hockenheim : WeatherSpark donne environ 32 % de chance d'un jour humide en juillet, avec un seuil d'au moins 0,04 pouce de précipitation (environ 1,016 mm). https://weatherspark.com/m/60964/7/Average-Weather-in-July-in-Hockenheim-Baden-W%C3%BCrttemberg-Germany
- Nürburg : WeatherSpark donne environ 27 % de chance d'un jour humide en automne, avec le même seuil. La page est saisonnière ; 27 % n'est donc pas une mesure isolée du mois d'octobre. https://weatherspark.com/s/54422/2/Average-Fall-Weather-in-N%C3%BCrburg-Rheinland-Pfalz-Germany

## Interprétation et limites

- Le sec reste le scénario le plus probable : 68 % et 73 %.
- La pluie reste une possibilité significative : 32 % et 27 %.
- Les statistiques sont des probabilités quotidiennes climatiques, pas des probabilités spécifiquement mesurées pendant les heures de course. Leur utilisation comme probabilité de session est une approximation explicite, à réviser si une série horaire locale de meilleure qualité est obtenue.
- Les deux références historiques ne sont pas remplacées par ces probabilités : Hockenheim 2019 est documenté comme course humide et changeante ; Nürburgring 2020 comme course fraîche et nuageuse, malgré un week-end humide.
- La sélection pluie/sec est déterministe par seed afin que les simulations restent reproductibles.

## Garde-fous

- V292 applique désormais les deux probabilités calibrées dans ses profils climatiques ; le module V352 conserve les sources, la méthode et les limites. Aucun autre profil V292 n'est modifié.
- Aucun chiffre n'est injecté dans V290 comme observation historique.
- Aucun coefficient V46, fenêtre V255, règle de pneus, chrono, usure ou moteur de production n'est modifié.
- Les valeurs calibrées sont utilisées par le générateur V292 pour Hockenheim et Nürburgring. Leur source et leur incertitude restent documentées ; toute calibration plus précise nécessitera des données horaires locales.

## Exécution

`PYTHONPATH=runtime:. python -m pytest -q V352/test_german_weather_calibration_v352.py`


## Validation CI — 31 décembre 2026

Workflow [52961728928](https://github.com/arnorafter/jeu-f1/actions/runs/52961728928) terminé avec succès : V292 **8/8 tests** et V352 **5/5 tests**, soit 13 tests verts. Le générateur V292 et l'overlay V352 sont reproductibles par seed ; le sec reste l'issue la plus probable. Seules les probabilités des deux profils allemands ont été modifiées. Cette validation confirme le code et les garde-fous, pas l'adoption en production des probabilités climatologiques.
