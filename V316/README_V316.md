# V316 — affinités pilote-circuit

La matrice issue des 324 associations validées du classeur V18 est intégrée en données versionnées. Les libellés historiques « Défavorable » sont normalisés en « Peu apprécié ». Les alias de calendrier Mexique→Mexico, Brésil→Brazil et Australie→Australia sont explicites.

Barème officiel du gain sur un tour complet : ultra-favori +0,30 s ; favori +0,15 s ; neutre 0 s ; peu apprécié −0,15 s ; détesté −0,30 s. Chaque pilote dispose de 3 associations dans chaque catégorie favorable/défavorable extrême et de 6 neutres. Les 324 couples sont contrôlés strictement.

**Règle unique :** chaque tour est divisé en trois tiers égaux. Le gain/malus du tour est réparti en trois contributions identiques, sans paramètre de distance ni conversion. Le moteur reçoit directement le gain par tour ; il retranche le gain positif au temps réalisé. Exemples : +0,30 s = +0,10 s par tiers ; +0,15 s = +0,05 s par tiers ; −0,15 s = −0,05 s par tiers ; −0,30 s = −0,10 s par tiers. La somme des trois tiers restitue le barème du tour.

Les tours de formation sont exclus. Aucun coefficient de chronométrie pilote ni aucune pondération globale n'est modifié.

Tests :
python -m unittest V316.test_pilot_circuit_affinity_v316 V91.test_circuit_affinity_thirds_v91 -v
python -m pytest -q V91/test_circuit_affinity_three_thirds_v91.py

## Garde d'intégrité des matrices injectées — V324

Les matrices fournies explicitement sont validées comme les données versionnées : 18 pilotes officiels, 18 GP officiels par pilote et codes entiers du barème. Une matrice vide ne déclenche plus de fallback silencieux vers les données embarquées.

La règle des trois tiers est la seule méthode active de calcul des affinités.
