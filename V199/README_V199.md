# V199 — sensibilité temporelle des comparaisons GPS/positions

## Objectif
V199 encadre chaque snapshot de rang V190 par les deux timestamps GPS communs les plus proches disponibles pour les deux pilotes. Le but est de distinguer un désaccord stable d'un désaccord pouvant provenir d'un changement d'ordre entre deux mesures GPS.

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
