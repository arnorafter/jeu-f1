# V286 — registre des tentatives de qualification observées

V286 ajoute une couche de collecte et de classement des chronos déjà observés en Q1, Q2 ou Q3.

- Le roster explicite de 18 pilotes est obligatoire.
- Une tentative doit fournir son identifiant, son pilote, son chrono et exactement trois secteurs positifs.
- La somme des trois secteurs doit correspondre au chrono à 0,002 s près.
- Seule la meilleure tentative observée de chaque pilote est conservée.
- Les pilotes sans tentative restent sans position et sans chrono : aucune donnée n'est générée.
- Les égalités sont ordonnées par identifiant pilote uniquement pour stabiliser l'affichage ; aucun départage sportif n'est appliqué.
- Aucun pilote n'est éliminé : les règles d'élimination et le nombre de tentatives autorisées restent hors de ce contrat.

V284 reste propriétaire de l'effet de note pilote (75 neutre, 24 points = 0,200 s par tour, Q1/Q2 uniquement). V285 reste propriétaire du calcul des partiels estimés. V286 ne modifie ni leurs paramètres ni leurs résultats ; il consomme des temps terminés.

Test : `python -m pytest -q V286/test_qualifying_attempt_ledger_v286.py`.

## Raccordement au serveur

`POST /api/new-game/qualifying/attempts` appelle directement V286 avec les 18 identifiants du roster officiel V53. La requête transmet uniquement des tentatives observées (`session` et `attempts`) ; les pilotes sans tentative restent sans chrono ni position. Les contrôles HTTP sont dans `test_runtime_contract_v286.py` et la régression V86 les exécute.
