# V319 — Consolidation de couverture des six caractéristiques sur 18 GP

## Livrable
- 108 cellules GP × caractéristique (18 × 6), plus un résumé par GP.
- Consomme exclusivement des intervalles candidats compatibles V318.
- Applique l'allocation exclusive V318 : freinage > courbes > accélération.
- Contrôle la conservation des distances allouées.
- Sépare strictement les intervalles alloués, la télémétrie V307 et les géométries candidates V310.

## Garde-fous
- V307 : 13 GP télémétrie brute, 3 agrégés, 2 géométrie seule.
- Les distances de freinage/pleine charge absentes restent absentes.
- V308 : les nombres de portions sont qualitatifs, jamais convertis en mètres.
- V310 : les six longueurs sont des candidates géométriques non validées, jamais assimilées à une couverture mesurée.
- Aucun intervalle fourni = cellule « MISSING_CANDIDATE_INTERVALS », pas une valeur inventée.
- Aucun calcul de gain chronométrique, de note pilote ou de coefficient V4.

## Exécution
`python -m unittest V319/test_six_feature_coverage_consolidation_v319.py -v`

L'API `build_v319_coverage(candidate_intervals_by_gp)` accepte un dictionnaire indexé par nom GP. Chaque liste contient des intervalles `feature/start_m/end_m` définis par les étapes amont. L'appel sans donnée produit volontairement 108 cellules manquantes avec leur provenance, et non un faux bilan rempli.
