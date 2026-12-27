# V185 — correction exacte de l’alignement GPS sur polylignes

## Résultat
**12 circuits / 72 tours : les 12 passent les contrôles d’alignement.**

V185 reprend exactement les 12 circuits et 72 tours bruts de V180. La géométrie d'origine n'est ni remplacée ni déformée. Le défaut de V182 venait de la comparaison GPS avec les seuls sommets de la géométrie : sur les tracés peu denses, cette distance point-à-sommet surestimait la distance réelle au segment.

## Méthode corrigée
- Le tracé original est conservé sans spline, lissage, mise à l'échelle ni déplacement.
- Un index spatial échantillonné tous les 1 m sert uniquement à repérer les segments candidats.
- La distance finale est calculée par projection orthogonale exacte sur les segments originaux.
- L'ICP rigide 2D reste inchangé dans son principe : 8 rotations initiales, ajustement robuste sur les 85 % de distances les plus faibles, métriques finales sur tous les points.
- La couverture et la direction sont calculées sur la distance curviligne projetée, sans dépendre de la densité des sommets.

Un test compare le résultat de l'index rapide à une recherche exhaustive sur tous les segments et vérifie l'égalité des distances et projections.

## Résultats
- 72/72 tours analysés, six par circuit.
- RMSE maximal : 7,459 m (Barcelone).
- Couverture minimale : 97,696 % (Brésil).
- Cohérence directionnelle minimale : 99,636 % (Zandvoort).
- Écart maximal de longueur à la référence : 0,393 % (Australie).
- 12/12 passent : RMSE <10 m, couverture ≥95 %, direction ≥95 %, écart de longueur ≤1 %.

Les trois circuits rejetés ou exclus par V182 passent désormais avec la distance point-segment exacte :
- Abu Dhabi : RMSE maximal 3,777 m.
- Imola : RMSE maximal 2,544 m.
- Zandvoort : RMSE maximal 3,211 m.

## Limites conservées
- Abu Dhabi, Imola et Zandvoort utilisent toujours la géométrie bacinger GeoJSON : elle reste non officielle et ne fournit pas de largeur de piste. L'alignement GPS passe, mais une revue visuelle reste recommandée avant de figer les portions physiques.
- Les centrelines TUMFTM portent également une réserve de contrôle visuel et des largeurs estimées depuis imagerie satellite.
- L'alignement valide le raccord GPS/centreline ; il ne valide pas encore les six volumes événementiels ni les gains chronométriques des pilotes.
- Les pilotes 2024 sont des instruments de mesure uniquement.

## Reproduction
python V185/align_openf1_gps_to_centerline_v185.py --raw-root /chemin/v180-openf1-qualifying-raw --geometry-workbook /chemin/Calcul_geometrie_portions_18_circuits_v1_2.xlsx --output /chemin/alignment_audit_v185.json

Tests : PYTHONPATH=. pytest -q V185/test_align_openf1_gps_to_centerline_v185.py

## Gouvernance
Aucune note des 18 pilotes du jeu, seconde, coefficient V4, règle sportive ou caractéristique Qualifications n'est modifiée.
