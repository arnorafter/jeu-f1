# V352 — calibration climatologique allemande — compte rendu
Date : 31 décembre 2026

## Livrable
- `V352/german_weather_calibration_v352.py`
- `V352/test_german_weather_calibration_v352.py`
- `V352/README_V352.md`

## Probabilités retenues
- Hockenheim, juillet : 32 % humide / 68 % sec (WeatherSpark, probabilité quotidienne de précipitation ≥ 0,04 pouce).
- Nürburgring, automne comme proxy d'octobre : 27 % humide / 73 % sec (WeatherSpark, même définition). La source n'expose pas une valeur propre au seul mois d'octobre : approximation explicitement conservée.

## Fonctionnement
Le module effectue un tirage pluie/sec déterministe à partir de la seed, puis réutilise la génération lap-par-lap V292 avec override explicite. Les métadonnées conservent les probabilités, la source et la limite d'interprétation.

## Validation
Workflow [52961728928](https://github.com/arnorafter/jeu-f1/actions/runs/52961728928) terminé avec succès :
- V292 : 7 tests réussis.
- V352 : 5 tests réussis.
- Total : **12 tests réussis**.

## Garde-fous
- V292 inchangé.
- Pas de modification de la météo historique V290 ni d'injection de fausses observations.
- Pas de promotion en règle de production.
- Aucun changement des coefficients V46, fenêtres V255, règles de pneus, chronos, usure ou moteur course.
- PR #194 reste ouverte et non fusionnée.
