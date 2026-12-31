# V349 — sensibilité exploratoire au drainage des circuits

V349 reprend V348 (72 scénarios sur les distances officielles V272) et compare trois valeurs de drainage explicitement contrôlées : 0,25 (bas), 0,50 (référence) et 0,75 (haut). Les niveaux bas et haut sont comparés à la référence pour chaque GP et chacun des quatre profils météo, soit 144 comparaisons.

L'audit relève :
- la variation moyenne absolue de l'eau effective utilisée par le classement exploratoire V46 ;
- le nombre de tours où le meilleur composé exploratoire change ;
- le nombre de tours où l'ordre complet des cinq composés change ;
- la confirmation que l'état d'eau retenue tour par tour reste identique entre niveaux de drainage.

## Limites
Les valeurs de drainage sont des entrées de sensibilité, pas des mesures des circuits. Elles ne constituent ni des coefficients validés, ni des règles de jeu. Le modèle V46 reste exploratoire ; aucune fenêtre V255, règle pneu, performance, chronométrie ou usure de production n'est modifiée.

## Tests
`python -m unittest V349.test_drainage_sensitivity_v349 -v`
