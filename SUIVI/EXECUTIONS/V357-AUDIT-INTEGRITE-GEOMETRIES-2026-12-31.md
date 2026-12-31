# V357 — audit d'intégrité des géométries de circuit — 31 décembre 2026, 13h56 UTC

## Travail effectué
- PR #201 / V356 fusionnée dans main après succès des quatre workflows : V356, V318, V294 et V295/V296.
- Lecture des contrats V115, V141, V160, V161, V162, V354, V87 et V91.
- V141 fournit 12 lignes centrales TUMFTM en coordonnées métriques ; V115 conserve 18 profils géométriques simplifiés distincts. V160/V161 attendent un solveur de mouvement et des paramètres explicites ; V162 produit des profils modélisés, non empiriques.
- Création additive de V357 : contrôle de cohérence du dataset V141, identités uniques, compteurs de points, coordonnées finies, segments non nuls et longueur de polyligne diagnostique.
- Six tests utilisent le véritable dataset V141. Workflow GitHub Actions dédié ajouté.

## Limites préservées
V357 ne certifie pas la précision topographique et ne remplace pas V115. Aucune valeur de vitesse, accélération, adhérence, télémétrie, position Safety Car, probabilité d'incident ou règle de course n'est créée. Aucune donnée V162 n'est convertie en calibration empirique.

## Livrables
- `V357/track_geometry_integrity_audit_v357.py`
- `V357/test_track_geometry_integrity_audit_v357.py`
- `V357/README_V357.md`
- `.github/workflows/v357-track-geometry-integrity.yml`

## Validation
Tests et workflow dédiés déclenchés par la PR #202 ; statut à confirmer après exécution CI.
