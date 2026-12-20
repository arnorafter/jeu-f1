# V116 — adaptateurs des entrées officielles vers le moteur

V116 convertit les 18 lignes du roster V53 en objets `DriverProfileV51` validés et les 18 profils géométriques V115 en objets `CircuitProfile` V40.

Les longueurs de piste viennent du classeur de calibration. Les facteurs V40 abrasion, énergie latérale, traction, freinage et charge moteur restent explicitement neutres à 1.0 ; la température de référence reste le défaut V40 à 30 °C. Ces facteurs ne sont pas présentés comme des mesures de télémétrie.

Le script `prepare_runtime_v116.py` restaure depuis l'archive historique versionnée les sept fichiers runtime nécessaires. Render exécute ce script au build ; le serveur ajoute ensuite le dossier runtime au chemin Python.

## Limite
V116 raccorde les profils pilotes et circuits aux modèles moteur. Il ne fabrique pas encore les `RaceCarV91` ni les `GrandPrixPlanV103` : les temps de base, carburants, distances de course/tours, stratégies et réglages par GP restent des entrées distinctes à définir à partir des sources validées.

Tests : `python -m pytest -q V116/test_f1_simplified_engine_inputs_v116.py`.