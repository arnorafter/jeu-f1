# V194 — comparaison longitudinale au moment des candidats

## Objectif
V194 compare, pour chaque candidat V192, la progression longitudinale des deux pilotes sur un centerline disponible, au plus proche échantillon GPS enregistré de l'horodatage source de l'événement.

## Méthode
- Reprise des échantillons GPS bruts V192 et des géométries TUMFTM V141.
- Alignement rigide 2D multi-départs (rotation et translation, sans mise à l'échelle).
- Projection de chaque échantillon sur le sommet de centerline le plus proche, puis calcul de la distance curviligne dans le sens de course.
- Pour chaque candidat, sélection du plus proche échantillon enregistré pour chaque pilote ; aucun point intermédiaire n'est interpolé.
- Calcul d'un écart longitudinal circulaire signé entre les deux pilotes. Le décalage temporel réel entre les deux échantillons est conservé dans le rapport.

## Garde-fous
- Chaque ligne est `LONGITUDINAL_POSITION_DIAGNOSTIC_ONLY`, jamais une confirmation de dépassement.
- Aucun seuil de temps, de distance, de proximité ou de gain n'est introduit.
- La position latérale n'est pas disponible dans les flux utilisés et n'est pas inférée.
- Les circuits sans géométrie, événements sans tour apparié et données position clairsemées restent explicitement visibles.
- Les arrêts, neutralisations, pénalités et changements de tour doivent être recoupés séparément avant toute interprétation.
- Aucune règle sportive, aucun coefficient et aucune caractéristique des pilotes du jeu ne sont modifiés.

## Exécution
`python -m V194.compare_event_relative_progress_v194 --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V194/test_compare_event_relative_progress_v194.py`
