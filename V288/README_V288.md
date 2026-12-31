# V288 — difficulté adaptative des stratégies pneus IA

## Objectif
V288 ajoute une difficulté adaptative à la politique pneus V287 sans remplacer
ni modifier les règles sportives, le modèle physique ou les choix du joueur.

## Modes
- `easy`, `normal`, `hard` : niveau demandé explicitement.
- `adaptive` (par défaut) : niveau déterminé à partir de la moyenne des sept
  attributs publics V53 (`tyre_management`, `tactics`, `risk`, `dry`,
  `overtaking`, `defense`, `qualifying`) des trois pilotes de l'équipe du
  joueur. Moyenne inférieure à 75 : easy ; de 75 à moins de 85 : normal ;
  85 ou plus : hard.

## Effet de difficulté
V288 enveloppe les décisions V287 et ajuste uniquement la fenêtre de tour
choisie pour les arrêts : easy tend à avancer la décision de 2,5 % de la
distance, hard à la retarder de 2,5 %, normal conserve la décision V287.
Les composés, le nombre d'arrêts, les stocks, les distances officielles et
les validations V284/V94 restent inchangés. Cette variation est un choix
comportemental de l'IA, pas un seuil d'usure ou un coefficient physique.

## Équité et limites
La résolution adaptative lit uniquement les attributs publics V53 des trois
pilotes de l'équipe du joueur. Le fournisseur IA reçoit ensuite le GP, l'équipe
adverse, ses trois pilotes, les tours officiels et la graine technique. Il ne
reçoit pas les réglages du joueur, ses résultats de course, les optima cachés,
la météo ou la dégradation. Aucune adaptation fondée sur les résultats en
course n'est encore revendiquée.

## Raccordements
V111 utilise V288 pour `/api/new-game/validate-engine-inputs` et le parcours
de lancement V119. Le payload peut fournir `opponent_ai_difficulty` avec
`easy`, `normal`, `hard` ou `adaptive`. L'absence du champ signifie
`adaptive`. Le rapport de validation expose le niveau demandé, le niveau
résolu et la moyenne publique utilisée.

## Tests
```bash
python -m pytest -q V288/test_opponent_tyre_difficulty_v288.py
```


## Interface joueur
V113 expose les quatre choix dans la configuration de nouvelle saison. Le mode
adaptatif est présélectionné ; le choix est conservé dans le brouillon local et
transmis sous `opponent_ai_difficulty` dans le payload. V111 ne crée le
fournisseur V288 que lorsqu'une stratégie pneus joueur explicite est présente,
afin de préserver les parcours historiques qui ne demandent pas encore cette
fonctionnalité.
