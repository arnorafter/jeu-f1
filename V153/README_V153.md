# V153 — comparaison chronométrique contrôlée des 18 pilotes

V153 étend le protocole exploratoire V152 à l'ensemble des 18 pilotes officiels.

## Protocole
- Australie / Albert Park, profil simplifié V116.
- Même chrono de base voiture pour les 18 pilotes : 74,9546706093293 s.
- Même carburant initial (40 kg), même composé de départ (Medium), même équipe (70), même variation de rythme (0 s).
- Course de 10 tours, arrêt commun au tour 5 avec passage en Hard.
- Graine fixe 20261221 pour rendre l'expérience reproductible.
- Classement par temps cumulé des 10 tours, avec delta au plus rapide. Les temps de chaque tour sont conservés.

## Portée et limites
Cette expérience compare les réponses complètes du moteur existant dans une grille de 18 voitures identiques. Les interactions de course (position, dépassement, défense et décisions V51) font partie du comportement observé. Elle ne sépare donc pas encore chaque effet individuel de ces interactions.

V153 n'invente aucune conversion note → secondes, ne change aucun coefficient gelé et ne modifie pas le moteur de production. Les valeurs V40/V41 restent exploratoires. Les résultats ne doivent pas être utilisés comme calibration définitive.

## Test
`python -m pytest -q V153/test_f1_full_grid_driver_chrono_experiment_v153.py`
