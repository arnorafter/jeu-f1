# V316 — affinités pilote-circuit

La matrice issue des 324 associations validées du classeur V18 est intégrée en données versionnées. Les libellés historiques « Défavorable » sont normalisés en « Peu apprécié ». Les alias de calendrier Mexique→Mexico, Brésil→Brazil et Australie→Australia sont explicites.

Barème de référence sur un tour complet : très favorable −0,30 s ; favorable −0,15 s ; neutre 0 s ; peu apprécié +0,15 s ; très défavorable +0,30 s. Chaque pilote dispose de 3 associations dans chaque catégorie favorable/défavorable extrême et de 6 neutres. Les 324 couples sont contrôlés strictement.

Le taux est réparti sur la distance du circuit : `delta_s_par_mètre = delta_s_par_tour / lap_length_m`. Les longueurs sont lues dans V115. V316 attache ce taux aux voitures sans modifier le temps de base. Le moteur V101 le répartit ensuite en trois contributions égales correspondant à trois secteurs de métrage identique : `delta_s_secteur = delta_s_par_tour / 3`. Pour un tour de 4 000 m, chaque secteur mesure exactement 1 333,333… m (la précision est conservée, aucun arrondi à 1,33 km). Le barème par secteur est donc −0,10 s ou −0,05 s pour les affinités positives, 0 s pour neutre, et +0,05 s ou +0,10 s pour les affinités négatives. La somme des trois secteurs restitue exactement le barème du tour.

La physique des pneus, la consommation de carburant et l'usure moteur restent calculées une seule fois par tour via un seul appel à `simulate_integrated_lap`. Seul le chronométrage d'affinité est réparti en trois secteurs. Les tours de formation sont exclus. Aucun coefficient de chronométrie pilote ni aucune pondération globale n'est modifié.

Tests : `python -m pytest -q V316/test_pilot_circuit_affinity_v316.py V91/test_circuit_affinity_distance_v91.py V91/test_circuit_affinity_sectors_v91.py`.


## Garde d'intégrité des matrices injectées — V324

Les matrices fournies explicitement sont validées comme les données versionnées :
18 pilotes officiels, 18 GP officiels par pilote et codes entiers du barème.
Une matrice vide ne déclenche plus de fallback silencieux vers les données embarquées.
Le barème, les 324 associations, les distances et les effets chronométriques restent inchangés.

Tests : `python -m unittest V316.test_pilot_circuit_affinity_v316 -v`.
