# V286 — composition des stratégies pneus sur les plans préparés V257

V286 applique les décisions de pneus au tuple de plans V103 déjà préparé par V257. Cette étape évite de reconstruire les plans et préserve les pénalités de réglages déjà appliquées.

## Contrat
- Entrée : les 18 plans préparés, l'écurie du joueur, les stratégies explicites des trois pilotes pour chacun des 18 GP et un fournisseur IA injecté.
- Le fournisseur IA est appelé séparément pour chaque GP et chacune des cinq écuries adverses (90 appels), avec uniquement le GP, l'écurie, ses trois pilotes, la distance de course V272 et une graine technique.
- Les 54 décisions joueur et 270 décisions adverses sont validées par V284.
- Les composés de départ sont appliqués à chaque voiture ; les arrêts explicites sont convertis en objets `PitPlanV91`.
- V94 valide ensuite les 18 allocations de chaque GP.
- Les configurations de course, réglages/penalités V253, météo, pertes voie des stands, Safety Car, distances et graines restent inchangés.

## Garde-fous
- Par défaut, refuse les plans qui contiennent déjà des arrêts. Le lanceur V119 n'autorise le remplacement qu'après réception d'un jeu complet de stratégies joueur et d'un fournisseur IA explicite ; les anciens plans V117 sont alors remplacés par ces décisions validées, pas par des valeurs générées.
- Refuse toute manche, pilote, équipe ou décision manquante.
- Aucun composé, tour d'arrêt, météo, seuil d'usure ou perte de temps n'est inventé.
- Le fournisseur est obligatoire ; V286 n'introduit aucune politique IA de production par défaut.

## Intégration
V119 accepte maintenant un argument d'injection `opponent_tyre_strategy_provider`. Si le payload contient `player_tyre_strategies_by_gp`, V119 exige d'abord le parcours V257 (réglages explicites joueur et cinq IA), puis applique V286. Sans fournisseur de stratégie pneus, V119 échoue explicitement et ne lance pas la simulation.

## Tests
`python -m pytest -q V286/test_prepared_tyre_strategy_binding_v286.py V286/test_v119_tyre_strategy_integration_v286.py`
