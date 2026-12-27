# V271 — référentiel géométrique des 18 circuits

V271 expose les longueurs au tour déjà présentes dans V115. Le module vérifie l'ordre complet des 18 GP, la cohérence mètres/kilomètres et la positivité des longueurs.

Il ne crée aucun nombre de tours par circuit. La fonction de distance totale exige un entier explicite fourni par l'appelant ; elle multiplie seulement cette entrée par la longueur au tour connue. Elle n'est pas encore un raccordement de la règle de distance de course à V117.

Hockenheim et Nürburgring restent deux circuits distincts. Aucune valeur historique, chrono, règle sportive, coefficient ou paramètre de course n'est remplacé.

Tests : V271/test_race_distance_reference_v271.py et extension du test de manifeste V264.
