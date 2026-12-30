# V316 — affinités pilote-circuit

La matrice issue des 324 associations validées du classeur V18 est intégrée en données versionnées. Les libellés historiques « Défavorable » sont normalisés en « Peu apprécié ». Les alias de calendrier Mexique→Mexico, Brésil→Brazil et Australie→Australia sont explicites.

Barème de référence sur un tour complet : très favorable −0,30 s ; favorable −0,15 s ; neutre 0 s ; peu apprécié +0,15 s ; très défavorable +0,30 s. Chaque pilote dispose de 3 associations dans chaque catégorie favorable/défavorable extrême et de 6 neutres. Les 324 couples sont contrôlés strictement.

Le taux est réparti sur la distance du circuit : `delta_s_par_mètre = delta_s_par_tour / lap_length_m`. Les longueurs sont lues dans V115. Sur 3 000 m, ±0,30 s/tour donne ±0,0001 s/m (±0,10 s/km) ; sur 6 000 m, ±0,00005 s/m (±0,05 s/km). Le produit taux × distance retrouve exactement le barème de référence. V316 attache ce taux aux voitures ; V91 l'accumule au calcul du tour. Le temps de base n'est pas modifié au lancement.

Le moteur étant actuellement calculé par événements de tour, l'effet est cumulé exactement sur la distance du tour, sans simulation d'une mise à jour à chaque mètre intermédiaire. Les tours de formation sont exclus. Aucun coefficient de chronométrie pilote ni aucune pondération globale n'est modifié.

Tests : `python -m pytest -q V316/test_pilot_circuit_affinity_v316.py V91/test_circuit_affinity_distance_v91.py`.
