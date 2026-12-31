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


## Application dans le générateur courant

Après validation de l'approche, les probabilités ont été appliquées aux deux entrées allemandes de `V292/CLIMATE_PROFILES` : Hockenheim 28→32 % et Nürburgring 36→27 %. Les 16 autres profils n'ont pas changé. V292 est ainsi le générateur utilisé par les adapters saison et course qui importent ce module.

La première CI post-application a confirmé V292 8/8, puis révélé une seule incohérence de nom de métadonnée dans V352 (1 échec / 5). Le nom a été harmonisé. La nouvelle CI PR [52962224413](https://github.com/arnorafter/jeu-f1/actions/runs/52962224413) était encore en attente au moment de la mise à jour ; la validation finale n'est pas revendiquée.


## Validation d'intégration après application aux profils V292

- V292/V352 : workflow [52962224413](https://github.com/arnorafter/jeu-f1/actions/runs/52962224413) vert — V292 8/8, V352 5/5, soit 13 tests réussis.
- Intégration saison : workflow [52962224459](https://github.com/arnorafter/jeu-f1/actions/runs/52962224459) vert — 162 tests et 65 sous-tests réussis, incluant V295/V296/V298, V300/V301.
- Régression V86 [52962224471](https://github.com/arnorafter/jeu-f1/actions/runs/52962224471) encore en cours à l'heure du relevé.
