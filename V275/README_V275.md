# V275 — raccordement des chronos de base par circuit

- Chaque plan V117 reçoit le chrono neutre du GP correspondant, calculé par V132 à partir des 1 350 portions et des ancres documentées des 18 circuits.
- Le chrono reste neutre : V92/V120 applique ensuite le potentiel moteur/châssis gelé exactement une fois. Le gain voiture n'est jamais incorporé une première fois dans le chrono V132.
- Les attributs pilotes existants restent traités par le moteur de course ; aucun coefficient pilote-vers-secondes n'est ajouté.
- La course interactive V261 passe maintenant par V92 avant d'appeler V101, comme la chaîne V103.
- Les entrées historiques `base_lap_time_s` au niveau pilote peuvent rester dans les anciens fichiers V117 pour compatibilité, mais ne pilotent plus les chronos : le circuit est la source de vérité.
- Hockenheim et Nürburgring sont compris dans les 18 GP, avec leurs ancres Q2 historiques respectives conservées par V132.
- Les réserves de géométrie et les vitesses de catégorie provisoires V132 restent visibles ; aucune calibration physique ou règle sportive n'est modifiée.

Tests : `python -m pytest -q V275/test_circuit_base_chrono_binding_v275.py V117/test_f1_season_plan_builder_v117.py V261/test_live_race_session_v261.py`
