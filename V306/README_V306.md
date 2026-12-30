# V306 — audit géométrique de couverture des 18 GP

Classeur source `Calcul_geometrie_portions_18_circuits_v1.xlsx`, SHA-256 vérifié : `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`, identique au hash de géométrie cité par V178. Feuilles : `Synthèse 18 circuits` et `Portions successives`.

Les 18 GP officiels possèdent une ligne géométrique. L'écart absolu maximal de longueur est de 0,393 %. Les sept circuits sans exposition V174 disposent d'un support structurel, mais pas de mesure de comportement pilote.

**Limites :** les zones de freinage (160 m avant un rayon inférieur à 100 m) et drapeaux traction sont des estimations géométriques, pas des événements mesurés. Les catégories ne remplacent pas V174/V178. Abu Dhabi, Imola et Zandvoort utilisent une géométrie GeoJSON non officielle sans largeur ; les centres TUMFTM et largeurs estimées demandent une validation visuelle. V306 ne déduit aucun événement par tour, aucune seconde et aucun coefficient. La télémétrie reste à 11/18.

Test : `PYTHONPATH=V306:V305:V304 python -m pytest -q V306/test_v2_geometric_support_audit_v306.py`. V2 reste sélectionnée comme base de travail, non définitivement gelée. Aucun raccordement au moteur.
