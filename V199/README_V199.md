# V199 — sensibilité temporelle des comparaisons GPS/positions

## Résultat vérifié — run V199
- CI réussie : [exécution 51934553362](https://github.com/arnorafter/jeu-f1/actions/runs/51934553362), tests et audit terminés avec succès.
- Artefact : [17905844256](https://github.com/arnorafter/jeu-f1/actions/runs/51934553362/artifacts/17905844256).
- 48 candidats conservés ; 31 événements ont une géométrie et deux tours GPS appariés, 12 sont sans centerline V141 et 5 sans correspondance de tour.
- 35 snapshots de position disposent d'un bracket GPS commun complet.
- 23 brackets concordent avec le rang enregistré.
- 11 brackets montrent le même ordre GPS contradictoire de part et d'autre du snapshot de rang.
- 1 bracket traverse un changement d'ordre longitudinal entre les deux mesures GPS (Espagne, pilote 55 / pilote 44).
- Les 11 désaccords stables peuvent correspondre à un changement de rang bref entre les échantillons GPS, à une limite de projection ou à un décalage entre les flux. Les 41 événements sans snapshot position postérieur ne permettent pas de trancher.
- Aucun dépassement confirmé ; `confirmed_passes=0`.

## Méthode
- Pour chaque snapshot de position, chercher le dernier timestamp GPS commun inférieur ou égal, puis le premier supérieur ou égal.
- Calculer l'ordre longitudinal GPS sur ces deux timestamps enregistrés.
- Comparer ces deux ordres à l'ordre de rang observé.
- Aucun point GPS n'est interpolé et aucun seuil temporel ou spatial n'est introduit.

## Garde-fous
- Un bracket GPS qui traverse un changement d'ordre est signalé comme tel, pas arbitré.
- Un désaccord stable reste un désaccord ; il ne devient pas une confirmation de dépassement.
- Les snapshots sans bracket complet restent explicites.
- Aucun placement latéral, coefficient ou règle sportive n'est inféré ou modifié.
- `pass_confirmed=false` pour tous les événements.

## Exécution
`python -m V199.audit_gps_bracket_sensitivity_v199 --v190 V190/overtake_telemetry_context_v190.json --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V199/test_audit_gps_bracket_sensitivity_v199.py`
