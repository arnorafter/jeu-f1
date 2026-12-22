# V182 — alignement GPS / géométrie des qualifications 2024

## Périmètre
V182 vérifie l'alignement des 66 tours GPS récupérés par V180 sur les 11 circuits ayant au moins 100 points géométriques dans le classeur source. Les sources par circuit sont respectées : TUMFTM pour neuf circuits, bacinger GeoJSON pour Abu Dhabi et Zandvoort. Imola est exclu car sa géométrie ne comporte que 84 sommets.

## Méthode
- Le classeur source est `Calcul_geometrie_portions_18_circuits_v1.xlsx` (SHA-256 : `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`).
- Les points XY sont lus dans l'onglet `Points géométriques` et les sources/longueurs dans `Synthèse 18 circuits`.
- Les coordonnées OpenF1 x/y sont converties en mètres avec l'échelle 0,1 ; aucun ajustement d'échelle n'est autorisé ensuite.
- Ajustement rigide 2D (rotation + translation), ICP multi-départs, ajustement robuste sur les 85 % de distances les plus faibles ; les métriques publiées sont calculées sur tous les points.
- Vérification de la couverture circulaire de la géométrie et de la cohérence du sens de progression.
- Longueur de boucle fermée comparée à la référence GeoJSON du classeur.
- Aucun point GPS n'est interpolé.

## Seuils
- RMSE complète d'alignement < 10 m.
- Couverture de centreline ≥95 %.
- Cohérence de progression ≥95 %.
- Écart de longueur centreline/référence : ≤1 % = accepté ; >1 % à 2 % = conditionnel ; >2 % = rejet.

## Résultat
Sur 11 circuits et 66 tours :
- **9 circuits acceptés** : Australie, Autriche, Espagne/Barcelone, Brésil, Canada, Chine, Japon, Mexique et Austin/COTA.
- **2 circuits rejetés** : Abu Dhabi (RMSE max 43,70 m) et Zandvoort (30,95 m). Leurs géométries GeoJSON ont respectivement 133 et 119 points, trop grossiers pour suivre correctement la trajectoire GPS.
- **Imola exclu** : seulement 84 points GeoJSON.

Le RMSE maximal des neuf circuits acceptés est 7,65 m. Les neuf circuits acceptés s'ajoutent aux sept circuits déjà validés par V178 ; après dédoublonnage, 13 des 18 GP disposent désormais d'une base GPS/géométrie validée. Cela ne signifie pas encore que les six volumes événementiels ont été recalculés sur ces 13 circuits.

## Gouvernance
Les pilotes 2024 restent uniquement des instruments de mesure. Aucun score des 18 pilotes du jeu, aucun coefficient, aucune règle sportive et aucun réglage gelé ne sont modifiés.

## Exécution
`python V182/align_openf1_gps_to_centerline_v182.py --raw-root /chemin/artefact-v180 --geometry-workbook /chemin/Calcul_geometrie_portions_18_circuits_v1.xlsx --output alignment_audit.json`

Tests :
`PYTHONPATH=V182 pytest -q V182/test_align_openf1_gps_to_centerline_v182.py`
