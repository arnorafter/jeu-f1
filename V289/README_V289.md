# V289 — adaptation des stratégies IA à partir des résultats observés

## Fonction
V289 ajoute une boucle séquentielle entre les Grands Prix. Avant de simuler un GP,
le moteur transmet à l'adaptateur uniquement les classements V95 des courses
déjà terminées. Les résultats du GP en cours ou des GP futurs ne sont jamais
accessibles à la décision courante.

## Règle comportementale
V289 calcule le classement des six constructeurs à partir des points réellement
attribués dans les classements V95 précédents. Les ex aequo conservent le même
rang. Les cinq écuries adverses adaptent ensuite uniquement leur fenêtre de tour
d'arrêt :
- constructeurs classés 1er ou 2e : décision d'arrêt avancée d'un tour ;
- constructeurs classés 5e ou 6e : décision retardée d'un tour ;
- autres rangs : décision V288 conservée.

Cette règle est une heuristique de comportement de l'IA, pas une modification
des règles sportives ou un coefficient physique. Elle ne modifie ni les composés,
ni le nombre d'arrêts, ni les stocks, ni la météo, ni la perte de temps aux stands.

## Équité et invariants
- Le fournisseur V288 reste responsable des décisions de base et de la difficulté
  choisie par le joueur.
- La stratégie des trois pilotes du joueur est conservée à l'identique.
- Les décisions des quinze pilotes IA sont régénérées pour le GP à venir à partir
  de V288, puis décalées selon le classement constructeur observé.
- Le nombre d'arrêts et les composés décidés par V288 sont conservés.
- V94 valide l'ensemble des 18 stratégies avant le départ.
- V103 ne transmet que les classements des courses achevées et refuse tout
  ajustement qui modifierait les voitures autrement que par les composés de départ
  ou les plans d'arrêt. Le circuit, la météo, les distances, les coefficients,
  la Safety Car, les points et les règles de course restent inchangés.

## Raccordement
V103 accepte un `plan_adjuster` séquentiel. V110 et V119 transmettent ce callback
jusqu'au moteur de championnat. V111 construit le callback V289 lorsque le
payload comporte les stratégies pneus du joueur, puis renvoie un rapport de
chaque GP avec le nombre de classements précédents utilisés.

Au premier GP, aucun résultat antérieur n'existe : V288 est utilisé sans
adaptation de classement. À partir du deuxième GP, V289 exploite les résultats
réels déjà enregistrés dans la même exécution du championnat.

## Tests
```bash
python -m pytest -q V289/test_observed_results_opponent_adaptation_v289.py
python -m pytest -q V103/test_f1_safety_car_season_v103.py V110/test_f1_season_runner_v110.py
```


## Couverture étendue
Les tests V289 vérifient la génération de plans sur les 18 distances officielles
V272 et un enchaînement V103 de deux Grands Prix : le premier sans historique,
le second adapté à partir du classement réellement produit par le premier.
