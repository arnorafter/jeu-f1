# V316 — affinités pilote-circuit

La matrice issue des 324 associations validées du classeur V18 est intégrée en données versionnées. Les libellés historiques « Défavorable » sont normalisés en « Peu apprécié ». Les alias de calendrier Mexique→Mexico, Brésil→Brazil et Australie→Australia sont explicites.

Barème appliqué directement au temps de base par tour : très favorable −0,30 s ; favorable −0,15 s ; neutre 0 s ; peu apprécié +0,15 s ; très défavorable +0,30 s. Chaque pilote dispose de 3 associations dans chaque catégorie extrême/favorable/défavorable et de 6 neutres. Les 324 couples sont contrôlés strictement.

V316 ajoute la contribution une seule fois par voiture au `base_lap_time_s` préparé. Aucun score, coefficient de chronométrie pilote ni pondération globale n'est modifié.

Test : `python -m pytest -q V316/test_pilot_circuit_affinity_v316.py`.
