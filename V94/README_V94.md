# V94 — validation de l'inventaire pneus du week-end

Le validateur dry V94 contrôle la stratégie fournie sans choisir de stratégie ni modifier la physique V91.

## Inventaire par pilote

- 6 trains slicks sur le week-end.
- 2 trains slicks réservés aux essais libres ; 4 trains slicks au maximum restent disponibles pour la course.
- 3 trains intermédiaires.
- 3 trains pluie.
- Au moins deux composés slicks différents doivent être utilisés en course.

La sortie V94 expose les stocks intermédiaires et pluie disponibles pour chaque pilote afin que l'interface et les contrôles de saison puissent s'appuyer sur le même inventaire validé.

## Limite fonctionnelle

La présence de trois trains intermédiaires et de trois trains pluie dans l'inventaire ne signifie pas que leur physique est disponible. V91 reste actuellement limité à l'intégration sèche et refuse les conditions de pluie. V94 ne choisit pas les arrêts, ne crée pas de stratégie météo et ne simule pas les pneus intermédiaires/pluie.

## Test

`PYTHONPATH=. python -m pytest -q V94/test_f1_tyre_strategy_v94.py`
