# V290 — source météo OpenF1 et résolution automatique

V290 récupère les températures médianes de la session Race. La session peut être fournie explicitement par `openf1_session_key`, ou résolue automatiquement lorsque le payload saison contient `openf1_auto_resolve: true`.

En mode automatique, V292 recherche le meeting non annulé correspondant au GP et à l'année de référence V272 (ou `openf1_reference_year` si explicitement fourni), puis sélectionne exactement une session Race. Les températures sont calculées sur les observations finies. Une absence ou ambiguïté bloque sans fabriquer de valeurs.

Les valeurs explicites existantes restent prioritaires ; les paires météo partielles sont rejetées. Les GP dont l'année de référence est antérieure à 2023, notamment Hockenheim 2019 et Nürburgring 2020, restent exclus de la résolution OpenF1.

Tests : `python -m pytest -q V290/test_openf1_race_weather_source_v290.py`.
