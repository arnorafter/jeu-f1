# V266 — pont manifeste de graines V265 vers le plan V117

## Fonction livrée
`attach_round_seeds_v266(season_payload, seed_manifest)` retourne une copie du payload V117 avec la graine du manifeste V265 affectée à chacun des 18 GP officiels. Le payload doit déjà contenir les 18 configurations de course V117 complètes.

## Contrôles
- schéma V117 et V265 version 1 ;
- exactement 18 manches, dans l'ordre officiel V114, côté manifeste et payload ;
- graine entière pour chaque GP ;
- une graine déjà présente dans le payload doit correspondre exactement à celle du manifeste, sinon rejet ;
- aucune mutation des entrées.

Le pont n'invente aucun chrono, carburant, météo, nombre de tours, stratégie pneus, arrêt ou scénario Safety Car. Il ne lance aucune simulation. Après pontage, le payload reste soumis à toutes les validations existantes de `build_season_plans_v117`.

## Test
`python -m pytest -q V266/test_f1_season_seed_bridge_v266.py`
