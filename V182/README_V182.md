# V182 — alignement GPS / centreline sur les qualifications 2024

## Périmètre
V182 vérifie l'alignement géométrique des 66 tours GPS récupérés par V180 sur les 11 circuits disposant d'une centreline TUMFTM. Imola est exclu car la géométrie disponible ne comporte que 84 sommets GeoJSON, insuffisants pour découper précisément freinages et courbures.

## Méthode
- Les coordonnées OpenF1 x/y sont converties en mètres avec l'échelle 0,1 ; aucun ajustement d'échelle n'est autorisé ensuite.
- Ajustement rigide 2D (rotation + translation), ICP multi-départs, ajustement robuste sur les 85 % de distances les plus faibles ; les métriques publiées sont calculées sur tous les points.
- Vérification de la couverture circulaire de la centreline et de la cohérence du sens de progression.
- Longueur de boucle fermée comparée à la référence GeoJSON du classeur de géométrie V2 (SHA-256 dans `geometry_reference_lengths_v182.json`).
- Aucun point GPS n'est interpolé.

## Seuils
- RMSE complète d'alignement < 10 m.
- Couverture de centreline ≥95 %.
- Cohérence de progression ≥95 %.
- Écart de longueur centreline/référence : ≤1 % = accepté ; >1 % à 2 % = conditionnel ; >2 % = rejet.

## Résultat
Sur 11 circuits et 66 tours :
- 9 circuits acceptés : Australie, Autriche, Espagne/Barcelone, Brésil, Canada, Chine, Japon, Mexique et Austin/COTA.
- Zandvoort reste conditionnel : écart de longueur de 1,35 %, layout/version à confirmer.
- Abu Dhabi est rejeté : écart de longueur de 5,03 % (5 546,6 m contre 5 281 m).
- Imola reste exclu faute de centreline détaillée.

Le RMSE maximal des 11 circuits analysés est 9,76 m ; sur les circuits acceptés, le maximum est 7,65 m. Les 9 circuits acceptés s'ajoutent aux sept circuits déjà validés par V178 ; après dédoublonnage, 13 des 18 GP disposent désormais d'une base GPS/géométrie validée. Cela ne signifie pas encore que les six volumes événementiels ont été recalculés sur ces 13 circuits.

## Gouvernance
Les pilotes 2024 restent uniquement des instruments de mesure. Aucun score des 18 pilotes du jeu, aucun coefficient, aucune règle sportive et aucun réglage gelé ne sont modifiés.

## Exécution
`python V182/align_openf1_gps_to_centerline_v182.py --raw-root /chemin/artefact-v180 --centerlines V141/tumftm_track_centerlines_v141.json --reference-lengths V182/geometry_reference_lengths_v182.json --output alignment_audit.json`

Tests :
`PYTHONPATH=V182 pytest -q V182/test_align_openf1_gps_to_centerline_v182.py`
