# V200 — support temporel des brackets GPS

## Objectif
Quantifier la largeur temporelle des brackets GPS communs produits par V199, pour distinguer les snapshots encadrés par deux mesures quasi simultanées de ceux dont l'ordre GPS est observé sur un intervalle plus large.

## Méthode
- Entrée : artefact vérifié V199 `gps_bracket_sensitivity_v199.json` (run 51934553362, artefact 17905844256).
- Pour chaque snapshot, calculer `before_offset_s`, `after_offset_s` et `bracket_width_s` à partir des timestamps enregistrés.
- Produire les distributions globales, par statut V199 et par circuit : minimum, médiane, P95 nearest-rank et maximum.
- Conserver les lignes individuelles et les cas incomplets.
- Rejeter les brackets dont les timestamps n'encadrent pas le snapshot de classement.

## Garde-fous
- Aucun point GPS interpolé.
- Aucun seuil temporel ou spatial ajouté : les distributions sont descriptives, pas des critères de validation.
- Aucun événement n'est promu en dépassement confirmé ; `pass_confirmed=false` partout.
- Aucun coefficient, règle, pondération ou calendrier sportif modifié.
- Les circuits sans centerline et les candidats sans tour apparié restent tels quels dans la source V199.

## Exécution
`python -m V200.audit_gps_bracket_temporal_support_v200 --v199 V199_INPUT/gps_bracket_sensitivity_v199.json`

## Tests
`PYTHONPATH=. python -m unittest -v V200.test_audit_gps_bracket_temporal_support_v200`

La CI télécharge l'artefact V199 vérifié, exécute les tests et produit un nouvel artefact V200.
