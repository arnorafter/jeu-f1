# V198 — comparaison point par point entre rang et GPS

## Objectif
V198 compare chaque snapshot de position V190 aux échantillons GPS V192 les plus proches pour les deux pilotes, après projection sur les centerlines V141 disponibles.

## Méthode
- Conserver les timestamps communs exacts des deux flux de position.
- Pour chaque snapshot, sélectionner indépendamment le plus proche échantillon GPS enregistré pour chaque pilote.
- Comparer l'ordre du classement officiel à l'ordre longitudinal estimé par projection GPS.
- Conserver les offsets temporels, distances au centerline et erreurs d'alignement.

## Garde-fous
- Aucun échantillon GPS ou rang n'est interpolé.
- Aucun seuil temporel ou spatial n'est introduit.
- Un désaccord n'est pas résolu automatiquement ; il reste visible avec ses données sources.
- Le classement ne donne pas la position latérale et la projection GPS ne confirme pas un dépassement.
- `pass_confirmed=false` pour tous les événements.

## Exécution
`python -m V198.audit_position_gps_pointwise_v198 --v190 V190/overtake_telemetry_context_v190.json --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V198/test_audit_position_gps_pointwise_v198.py`
