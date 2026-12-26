# V195 — encadrement temporel des changements d'ordre longitudinaux

## Objectif
V195 examine les échantillons GPS communs immédiatement avant et après chaque candidat V192, afin de voir si l'écart longitudinal signé change de signe au voisinage de l'horodatage source.

## Résultat vérifié — run V195
- CI réussie : [exécution 51932125806](https://github.com/arnorafter/jeu-f1/actions/runs/51932125806), tests et audit terminés avec succès.
- Artefact : [17905412907](https://github.com/arnorafter/jeu-f1/actions/runs/51932125806/artifacts/17905412907).
- 48 candidats conservés : 31 encadrés par des échantillons GPS communs, 12 sans géométrie V141, 5 sans correspondance de tour V192.
- Les 31 événements comparables disposent de 297 à 504 horodatages communs sur le tour des deux pilotes (médiane 360).
- Écart temporel absolu des échantillons immédiatement avant l'événement : médiane 0,120 s, maximum 0,366 s. Après l'événement : médiane 0,188 s, maximum 0,369 s.
- Sur les 31 comparaisons : 30 sans changement de signe longitudinal, 1 passage du positif au négatif, 0 passage du négatif au positif.
- Le seul changement de signe observé est dans le sens opposé à celui attendu pour l'attaquant déclaré dans le flux candidat. Il reste non classé et peut refléter une reprise de position, un événement source non équivalent à un dépassement en piste ou une limite de projection.
- Aucun dépassement n'est confirmé ; `confirmed_passes=0` et `pass_confirmed=false` pour chaque candidat.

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
