# V204 — recoupement rangs et distances GPS

## Objectif
Croiser les snapshots de classement V190 avec les distances GPS brutes V192, au timestamp candidat puis au premier snapshot de classement commun suivant.

## Méthode
- Comparer les rangs des deux pilotes uniquement aux timestamps de position exactement communs.
- Retenir le premier timestamp commun strictement postérieur à l'événement, s'il existe.
- Pour chaque snapshot de rang, encadrer l'horodatage avec le dernier et le premier timestamp GPS communs, puis calculer les distances GPS brutes enregistrées.
- Ne pas interpoler entre les deux mesures GPS.
- Conserver les changements de rang et les distances comme deux observations distinctes.

## Garde-fous
- Aucun seuil temporel ou spatial ; aucun GPS interpolé.
- Un changement de rang n'est pas assimilé à un dépassement en piste.
- Une distance GPS est une distance entre points, pas entre carrosseries.
- pass_confirmed=false partout ; aucune règle sportive ou aucun coefficient modifié.

## Tests
PYTHONPATH=. pytest -q V204/test_position_gps_rank_crosscheck_v204.py

## Exécution
python -m V204.audit_position_gps_rank_crosscheck_v204 --v190 V190/overtake_telemetry_context_v190.json --v192 V192/full_lap_overtake_telemetry_v192.json
