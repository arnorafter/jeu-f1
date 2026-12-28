# V297 — lancement du championnat pluvieux depuis la préparation V119

V297 est le parcours applicatif complet pour une nouvelle saison avec météo procédurale et physique pluie.

## Chaîne d'exécution
1. V293/V292 complète uniquement les températures et seeds absentes. Pour calculer ce prétraitement, un carburant provisoire est utilisé dans une copie temporaire ; il n'est jamais réinjecté dans les données de lancement.
2. V119 prépare réellement les 18 plans, l'IA des cinq équipes adverses, les stratégies pneus fournies et le carburant tactique V282.
3. V295/V294 exécute les 18 courses avec la pluie par tour et les coefficients V40 inchangés.
4. V95/V96 produisent les classements et le championnat.
5. V296 publie atomiquement le dashboard V104 enrichi des données météo.

## Ajustement entre les GP
V297 accepte le même callback que V103/V110 : il reçoit le plan du GP à venir et les classements déjà terminés. V295 applique les mêmes restrictions : seuls les pneus slicks de départ et les plans d'arrêts peuvent changer. Le roster, la configuration physique, la Safety Car et les références historiques sont protégés.

## Contrats conservés
- 18 GP dans l'ordre officiel, 18 pilotes et 6 équipes.
- Températures explicites conservées ; seules les valeurs absentes sont complétées.
- Le carburant tactique V282 reste actif : la valeur provisoire de construction V293 ne remplace jamais le calcul V119.
- Intensité de pluie obligatoire et explicite pour chaque GP réellement pluvieux.
- Pas de Q3, pas de pneus intermédiaires/pluie, pas de nouvelle stratégie automatique, pas de changement des règles ou coefficients validés.
- Aucun service météo externe ni paiement requis.

## Test
python -m pytest -q V297/test_rain_enabled_v119_launcher_v297.py
