# V275 — raccordement des chronos de base par circuit

- Chaque plan V117 reçoit le chrono neutre du GP correspondant, calculé par V132 à partir des 1 350 portions et des ancres documentées des 18 circuits.
- Le chrono reste neutre : V92/V120 applique ensuite le potentiel moteur/châssis gelé exactement une fois. Le gain voiture n'est jamais incorporé une première fois dans le chrono V132.
- Les attributs pilotes existants restent traités par le moteur de course ; aucun coefficient pilote-vers-secondes n'est ajouté.
- La course interactive V261 passe maintenant par V92 avant d'appeler V101, comme la chaîne V103.
- Les anciens champs pilote base_lap_time_s ne sont plus utilisés comme source de vérité ; le chrono propre au circuit est désormais la référence.
- Hockenheim et Nürburgring sont compris dans les 18 GP, avec leurs ancres Q2 historiques respectives conservées par V132.
- Les réserves de géométrie et les vitesses de catégorie provisoires V132 restent visibles ; aucune calibration physique ou règle sportive n'est modifiée.


## Validation CI

Workflow V86 [run 52291172075](https://github.com/arnorafter/jeu-f1/actions/runs/52291172075) : 546 tests réussis, 1 ignoré et 17 sous-tests réussis ; audit GPS V198 réussi. La suite couvre V275, V117, V261 et V264.
