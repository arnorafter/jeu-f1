# V192 — télémétrie GPS et positions sur le tour complet des candidats

## Objectif
V190 ne conserve que six secondes autour de 48 candidats d'événements OpenF1. V192 reprend ces candidats et récupère, pour chacun des deux pilotes, le tour complet qui contient l'horodatage de l'événement.

## Méthode
- Les tours sont récupérés séparément pour chaque pilote via l'endpoint OpenF1 `laps`, afin d'éviter la troncature possible d'une réponse de séance complète par la pagination API. OpenF1 renvoie parfois HTTP 404 lorsqu'une requête filtrée ne contient aucun tour : ce cas est traité comme une absence de données, sans masquer les autres erreurs HTTP. Le tour est retenu uniquement si l'horodatage appartient à l'intervalle `date_start` + `lap_duration` (tolérance de frontière explicite de 2 s).
- Aucun tour « le plus proche » n'est substitué lorsqu'aucun intervalle ne correspond.
- Les flux `location` et `position` sont récupérés sur le tour identifié, avec une marge technique d'une seconde.
- Les échantillons bruts sont conservés dans l'ordre chronologique. Aucune interpolation ni projection géométrique n'est effectuée.
- Les lectures sont mises en cache par séance, pilote et numéro de tour pour éviter les requêtes redondantes.

## Statuts
- `FULL_LAP_SAMPLES_COLLECTED` : chaque pilote possède au moins 20 échantillons GPS.
- `SPARSE_FULL_LAP_LOCATION` : un flux GPS ne satisfait pas ce minimum.
- `NO_LAP_MATCH_FOR_EVENT_TIMESTAMP` : le timestamp ne correspond à aucun tour documenté.
- Les circuits sans séance source restent explicitement présents.

## Limites
Ce livrable est une collecte brute, pas une confirmation de dépassement. La projection GPS sur le centreline, la vérification du sens de progression, la comparaison des positions de course, et l'exclusion des échanges liés aux stands/pénalités restent à effectuer. Aucun seuil de dépassement, gain, coefficient ou règle sportive n'est modifié.

## Tests
`PYTHONPATH=. pytest -q V192/test_collect_full_lap_overtake_telemetry_v192.py` (7 tests, dont les cas HTTP 404 et 429).
