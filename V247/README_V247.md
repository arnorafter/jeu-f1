# V247 — calibration moteur par séance (saison 2027)

Cette livraison crée les 216 cibles moteur distinctes approuvées pour les 18 GP, les trois états météo et les deux séances.

## Règle confirmée le 26 décembre 2026

- `engine_race_mode` conserve l'optimum V238/V239/V240 en course ; sa cible en qualification est inférieure de 7 points.
- `engine_qualifying_mode` conserve l'optimum V238/V239/V240 en qualification ; sa cible en course est inférieure de 7 points.

Les 216 lignes sont marquées APPROVED et dérivées des trois snapshots sources existants. Les six paramètres non moteur restent inchangés et partagés entre les séances. Aucun snapshot historique n'est réécrit.

## Vérification

`V247/test_engine_session_calibration_v247.py` contrôle les 216 clés uniques, la couverture des 18 GP et trois météos, les plages 0–100, l'écart de 7 points et la fidélité aux snapshots d'origine.

Le fichier `V244/engine_session_targets_2027.json` est le point d'entrée de V244/V245. Il est donc volontairement créé à l'emplacement déjà attendu par le moteur de résolution et l'API d'état de disponibilité.
