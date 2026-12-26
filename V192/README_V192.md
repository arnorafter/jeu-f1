# V192 — télémétrie GPS et positions sur le tour complet des candidats

## Objectif
V190 ne conserve que six secondes autour de 48 candidats d'événements OpenF1. V192 résout chaque événement sur les tours réels des deux pilotes, puis récupère les flux bruts GPS et positions du tour complet.

## Méthode
- Les tours sont récupérés séparément pour chaque pilote via l'endpoint OpenF1 `laps`, afin d'éviter la troncature possible d'une réponse de séance complète par la pagination API.
- Une réponse HTTP 404 sur une requête filtrée de tours est traitée comme une absence de données. Les autres erreurs HTTP, notamment 429, restent bloquantes.
- Le tour est retenu uniquement si l'horodatage appartient à l'intervalle `date_start` + `lap_duration` (tolérance de frontière de 2 s). Aucun tour « le plus proche » n'est substitué.
- Les flux `location` et `position` sont récupérés sur le tour identifié, avec une marge technique d'une seconde.
- Les échantillons bruts sont conservés dans l'ordre chronologique. Aucune interpolation ni projection géométrique n'est effectuée.
- Les lectures sont mises en cache par séance, pilote et numéro de tour pour éviter les requêtes redondantes.

## Résultat de collecte vérifié — OpenF1 2024
- Exécution GitHub Actions : [51929022085](https://github.com/arnorafter/jeu-f1/actions/runs/51929022085), terminée avec succès le 26 décembre 2026.
- Artefact : [17905391329](https://github.com/arnorafter/jeu-f1/actions/runs/51929022085/artifacts/17905391329), archive `v192-full-lap-overtake-telemetry-2024.zip`.
- 18 circuits conservés dans le fichier de sortie ; 16 circuits disposent d'une séance source dans V190 et les deux circuits allemands restent explicitement marqués sans séance OpenF1.
- 48 candidats traités : 43 avec les deux tours retrouvés et un flux GPS complet au sens du contrôle minimal, 5 sans correspondance de tour, 0 classé comme flux GPS clairsemé.
- Les 43 événements exploitables représentent 86 flux pilote-tour, 33 331 échantillons GPS et 331 échantillons de position.
- Par flux pilote-tour, le nombre d'échantillons GPS va de 297 à 530 (médiane 378,5). Les horodatages sont ordonnés ; aucun échantillon n'a été interpolé.
- Le flux de positions reste limité : 1 à 16 échantillons par pilote-tour (médiane 3). Il ne suffit pas, seul, à confirmer les échanges de position à l'intérieur du tour.
- Les 5 absences de correspondance concernent les trois candidats du Japon et deux candidats du Brésil (pilote 23 absent des données de tours filtrées). Un candidat brésilien reste exploitable.
- Les données GPS complètes sont présentes pour 15 circuits sur 18 : 14 circuits ont leurs trois candidats exploitables et le Brésil en a un. Le Japon a trois candidats sans correspondance de tour. Hockenheim et Nürburgring n'ont pas de séance dans la source OpenF1 utilisée.

## Statuts
- `FULL_LAP_SAMPLES_COLLECTED` : chaque pilote possède au moins 20 échantillons GPS. Ce statut ne certifie pas la densité du flux de positions.
- `SPARSE_FULL_LAP_LOCATION` : un flux GPS ne satisfait pas ce minimum.
- `NO_LAP_MATCH_FOR_EVENT_TIMESTAMP` : l'horodatage ne correspond à aucun tour documenté.
- Les circuits sans séance source restent explicitement présents.

## Limites et suite
Ce livrable est une collecte brute, pas une confirmation de dépassement. La projection GPS sur les géométries de circuit disponibles, la vérification du sens de progression et les contrôles stands/neutralisations restent à effectuer. Le dépôt possède une géométrie TUMFTM détaillée pour 12 circuits ; elle ne doit pas être extrapolée aux circuits absents. Les 2024 pilotes servent uniquement d'instrumentation externe, pas de caractéristiques des pilotes du jeu.
Aucune règle sportive, fenêtre, valeur de gain, seuil de duel ou coefficient n'est modifié. La tâche 57 reste bloquée jusqu'à la clôture de la tâche 56.

## Tests
`PYTHONPATH=. pytest -q V192/test_collect_full_lap_overtake_telemetry_v192.py` (7 tests, incluant les réponses HTTP 404 et 429).
