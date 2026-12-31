# V343 — scénarios pluie et fenêtres de composés

V343 ajoute une analyse déterministe, tour par tour, des fenêtres de pneus à partir des timelines météo V292. Il réutilise strictement les seuils validés V255 :

- sec / slick : 0–20 ;
- intermédiaire : 30–60 ;
- pluie : 70–100 ;
- bandes de transition : (20, 30) et (60, 70), avec ambiguïté conservée en cas d'égalité.

## Portée

V343 distingue la précipitation instantanée (RAIN/NONE) de l'eau retenue sur la piste (track_wetness). Une piste peut donc rester mouillée après l'arrêt de la pluie. Il détecte les changements de fenêtre candidate sans inventer un tour d'arrêt.

Il s'agit d'une première couche d'analyse de scénarios, pas encore de la physique des composés intermédiaires/pluie. Les températures optimales, coefficients d'adhérence, usure, aquaplaning, deltas de chronos et stratégie d'arrêt restent explicitement non disponibles. Aucun choix final de composé n'est déclaré tant que ces éléments ne sont pas calibrés et validés.

## Exécution

`python -m unittest V343.test_wet_tyre_scenario_v343 -v`

## Garde-fous

Aucune modification de V40, V91, V94, V255, V292, V294, V295 ou des règles d'inventaire. Aucun coefficient sportif ou résultat antérieur modifié.


La CI dédiée V343 exécute également la régression unitaire V342 corrigée afin de confirmer le garde-fou d'identité du championnat avant la suite des travaux météo.
