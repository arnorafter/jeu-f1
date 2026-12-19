# V95 — classement officiel et attribution des points

V95 complète l'enchaînement V92 → V93 par une attribution de points directement issue du classement final de course.

## Règles appliquées
- Barème figé : 10 / 6 / 4 / 3 / 2 / 1, uniquement pour les six premières places.
- En cas d'égalité parfaite du temps chronométré, les pilotes concernés reçoivent chacun la moyenne des points des positions qu'ils occupent.
- Une égalité entre les 6e et 7e places partage donc le point de la 6e place avec la 7e place, qui vaut zéro.
- Un écart chronométrique, même de 0,001 seconde, n'est pas une égalité.
- Les points pilotes sont agrégés par écurie pour produire le total de l'équipe sur le Grand Prix.

## Intégration
`simulate_classified_race_v95(cars, config, gp)` lance le moteur intégré V93, puis retourne le résultat de course et sa classification à points. `classify_race_v95` permet aussi de classer un résultat V93 déjà calculé.

## Limites
Cette version attribue les points d'un Grand Prix. Elle ne prétend pas encore gérer le classement cumulé d'une saison, les abandons non présents dans le résultat V91 ou les règles de départage au championnat. Aucune règle sportive ni coefficient de performance n'est modifié.
