# V185 — correction de l’alignement GPS sur polylignes à sommets espacés

## Résultat
**12 circuits / 72 tours : les 12 passent les contrôles d’alignement.**

V185 reprend exactement les 12 circuits et 72 tours bruts de V180. La géométrie d'origine n'est ni remplacée ni déformée. Le changement porte sur la mesure de distance utilisée par l'ICP : chaque segment de la polyligne fermée est subdivisé linéairement en segments d'au plus 1 m avant la recherche du plus proche voisin. Il n'y a ni spline, ni lissage, ni ajustement d'échelle.

## Pourquoi V182 rejetait trois circuits
V182 comparait chaque point GPS aux sommets originaux de la géométrie. Pour Abu Dhabi (133 sommets), Imola (84) et Zandvoort (119), l'espacement des sommets était trop grand ; la distance au sommet le plus proche surestimait la distance réelle au segment de centreline. Le rejet V182 était donc un artefact de discrétisation de la métrique, pas une preuve de mauvais tracé.

Après densification linéaire à 1 m, sans modifier la ligne :
- Abu Dhabi : RMSE maximal 3,804 m (contre plus de 43 m en V182).
- Imola : RMSE maximal 2,562 m (auparavant exclu faute de 100 sommets).
- Zandvoort : RMSE maximal 3,205 m (contre plus de 30 m en V182).

## Contrôles sur les 12 circuits
- 72/72 tours analysés, six par circuit.
- RMSE maximal : 7,404 m (Barcelone).
- Couverture minimale de centreline : 97,637 % (Brésil).
- Cohérence de direction minimale : 99,636 % (Zandvoort).
- Écart maximal de longueur à la référence : 0,393 % (Australie).
- 12/12 passent : RMSE <10 m, couverture ≥95 %, direction ≥95 %, écart de longueur ≤1 %.

Les résultats par circuit et les références des six tours sont dans alignment_audit_v185.json. Le script peut produire les résultats détaillés par tour à partir de l'archive V180 et du classeur source.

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
