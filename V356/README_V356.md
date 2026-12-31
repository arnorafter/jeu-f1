# V356 — audit de disponibilité spatiale Safety Car

## Constat vérifié

Le schéma `RaceStandingV91` contient notamment `lap`, `completed_laps`,
`progress_laps`, `elapsed_s` et `gap_to_leader_s`. Ces données permettent
un ordre temporel et une progression fractionnaire dans le modèle V91, mais ne
sont pas des positions spatiales en mètres.

Le README V91 précise également qu'il n'existe ni géométrie de piste, ni vitesse
spatiale Safety Car, ni compression physique du peloton. V101 ajoute un point
d'injection événementiel par tour, sans ajouter ces données.

## Livraison

V356 formalise un audit bloquant, exécuté contre les champs réels de
`RaceStandingV91`. Il énumère cinq sémantiques nécessaires à une future
simulation physique : position piste par voiture, horodatage associé, position
Safety Car, vitesse / planning approuvé de la Safety Car, et référence de
géométrie de circuit.

Le résultat reste volontairement `ready=False`, y compris si une liste de
noms de champs est passée au contrôle : une présence nominale ne prouve pas
la validité physique ou la provenance des données.

## Limites / règles conservées

Aucune valeur spatiale, vitesse, durée, distance, règle de rattrapage, seuil,
coefficient ou procédure de restart n'est créée. Aucun résultat de course,
chrono, règlement, pneu ou moteur n'est modifié. Pas de VSC.

## Tests

`PYTHONPATH=V91 python -m unittest discover -s V356 -v`
