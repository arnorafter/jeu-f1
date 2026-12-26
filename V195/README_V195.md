# V195 — encadrement temporel des changements d'ordre longitudinaux

## Objectif
V195 examine les échantillons GPS communs immédiatement avant et après chaque candidat V192, afin de voir si l'écart longitudinal signé change de signe au voisinage de l'horodatage source.

## Méthode
- Reprojection GPS sur les segments de centerline V141 disponibles, via l'alignement rigide V194.
- Appariement uniquement sur l'intersection exacte des horodatages enregistrés pour les deux pilotes.
- Sélection du dernier horodatage commun strictement antérieur et du premier strictement postérieur à l'événement.
- Calcul de l'écart longitudinal circulaire signé aux deux instants ; aucun point GPS n'est interpolé.
- Aucun intervalle temporel fixe ou seuil de décision n'est introduit.

## Garde-fous
- Un changement de signe est une observation géométrique longitudinale, pas une confirmation de dépassement.
- Chaque événement conserve `pass_confirmed=false`.
- Aucun placement latéral n'est inféré.
- Les circuits sans géométrie, événements sans tour apparié et absences d'échantillons avant/après restent explicites.
- Les arrêts, neutralisations, pénalités et changements de tour doivent être recoupés séparément.
- Aucune règle sportive, aucun coefficient et aucune caractéristique des pilotes du jeu ne sont modifiés.

## Exécution
`python -m V195.audit_bracketed_order_transitions_v195 --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V195/test_audit_bracketed_order_transitions_v195.py`
