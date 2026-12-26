# V194 — comparaison longitudinale au moment des candidats

## Objectif
V194 compare, pour chaque candidat V192, la progression longitudinale des deux pilotes sur un centerline disponible, au plus proche échantillon GPS enregistré de l'horodatage source de l'événement.

## Résultat vérifié — run V194
- CI réussie : [exécution 51931731435](https://github.com/arnorafter/jeu-f1/actions/runs/51931731435), tests et audit terminés avec succès.
- Artefact : [17905727310](https://github.com/arnorafter/jeu-f1/actions/runs/51931731435/artifacts/17905727310).
- 48 candidats conservés sur les 18 circuits : 31 comparaisons longitudinales possibles, 12 événements sans centerline V141, 5 sans correspondance de tour V192.
- Les 31 paires comparées utilisent un horodatage GPS identique entre les deux pilotes ; le décalage entre l'échantillon retenu et l'événement va de 0 à 0,187 s (médiane absolue 0,059 s).
- Écart longitudinal circulaire signé attaquant moins défenseur : minimum -19,681 m, médiane 4,511 m, maximum 40,228 m.
- Distance à la géométrie au point retenu : médiane des valeurs 2,829 m, maximum 7,765 m.
- Tous les événements conservent `pass_confirmed=false`. Aucun dépassement n'est confirmé par cette étape.

## Méthode
- Reprise des échantillons GPS bruts V192 et des géométries TUMFTM V141.
- Alignement rigide 2D multi-départs (rotation et translation, sans mise à l'échelle).
- Projection géométrique de chaque point GPS sur le segment de centerline le plus proche, puis calcul de la distance curviligne dans le sens de course. La projection sur un segment évite la quantification liée au seul sommet de centerline le plus proche.
- Pour chaque candidat, sélection du plus proche échantillon enregistré pour chaque pilote ; aucun point GPS intermédiaire n'est interpolé.
- Calcul d'un écart longitudinal circulaire signé entre les deux pilotes. Le décalage temporel réel entre les échantillons est conservé dans le rapport.

## Garde-fous
- Chaque ligne porte `pass_confirmed=false`.
- Aucune fenêtre, tolérance de rapprochement, seuil de distance ou seuil de décision n'est introduit.
- Le placement latéral est explicitement indisponible et n'est pas inféré.
- Les circuits sans géométrie, événements sans tour apparié et données position clairsemées restent explicitement visibles.
- Les arrêts, neutralisations, pénalités et changements de tour doivent être recoupés séparément avant toute interprétation.
- Aucune règle sportive, aucun coefficient et aucune caractéristique des pilotes du jeu ne sont modifiés.

## Exécution
`python -m V194.compare_event_relative_progress_v194 --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V194/test_compare_event_relative_progress_v194.py`
