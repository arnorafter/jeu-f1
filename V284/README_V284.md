# V284 — stratégie pneus par Grand Prix

V284 ajoute le raccordement des décisions de stratégie pneus à chaque manche de la saison.

## Contrat livré
- Le joueur fournit, pour chacun des 18 GP, les choix des trois pilotes de son écurie.
- Une politique IA injectée fournit les choix des trois pilotes de chacune des cinq écuries adverses ; elle est appelée séparément pour chaque couple GP/écurie.
- Chaque décision contient explicitement un composé de départ et une liste d'arrêts avec tour et composé.
- Le validateur refuse les composés inconnus, les tours non entiers ou hors course, les arrêts dupliqués, plus de quatre trains slicks en course, et l'absence de deux types slicks distincts.
- Les décisions sont transformées en starting_compounds propres à chaque GP et en pit_plans V117.
- V117 accepte désormais les composés de départ par manche, tout en conservant le comportement historique des anciens payloads qui n'en fournissent pas.

## Limites volontairement conservées
V284 ne fabrique ni composé, ni tour d'arrêt, ni température météo, ni dégradation, ni perte de temps aux stands. Le fournisseur IA est obligatoire et reçoit uniquement le GP, l'écurie, ses trois pilotes, le nombre de tours sourcé V272 et une graine technique. Il ne reçoit aucun optimum caché. La physique pluie/intermédiaire reste hors de ce pont ; V94 conserve le contrôle de la règle slick sèche.

## API Python
bind_tyre_strategies_v284(payload, player_team, player_strategies_by_gp, opponent_strategy_provider, seed=...)

Retourne les 18 plans V103 et un rapport de couverture. Le fournisseur IA doit retourner exactement trois décisions par écurie.

## Tests
python -m pytest -q V284/test_tyre_strategy_binding_v284.py

Le workflow .github/workflows/v284-tyre-strategy-binding.yml exécute les tests V284 ainsi que les régressions V117 et V94.
