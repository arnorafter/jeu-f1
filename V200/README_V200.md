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


## Résultat observé — run 51935454018
- CI dédiée terminée avec succès : 5 tests unitaires passés ; téléchargement de l'artefact V199 réussi ; analyse V200 exécutée ; artefact V200 téléversé : [17907630182](https://github.com/arnorafter/jeu-f1/actions/runs/51935454018/artifacts/17907630182).
- 48 événements conservés ; 35 snapshots de position analysés ; 35 brackets complets, 0 incomplet.
- Statuts : 23 brackets concordants, 11 désaccords stables, 1 bracket traversant un changement d'ordre longitudinal.
- Largeur des brackets : min 0,160 s ; médiane 0,320 s ; P95 nearest-rank 0,440 s ; max 0,440 s.
- Désaccords stables (11) : médiane 0,300 s, min 0,200 s, max 0,360 s. Brackets concordants (23) : médiane 0,360 s, min 0,160 s, max 0,440 s. Le seul bracket traversant un changement d'ordre mesure 0,320 s.
- Les distributions se chevauchent : la largeur temporelle seule ne sépare pas les désaccords des accords. Aucun seuil ne peut être justifié par ces résultats. Les 11 désaccords restent donc ambigus.
- Aucun dépassement confirmé ; aucune interpolation, règle sportive, coefficient ou pondération modifié.
