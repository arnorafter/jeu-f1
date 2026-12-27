# V265 — graines déterministes par saison et Grand Prix

V265 implémente la seule entrée technique que le manifeste V264 classe comme automatiquement assignable : la graine de simulation de chaque manche.

## Contrat
- Entrée : nom de saison (1 à 60 caractères) et, facultativement, graines explicitement fournies par Grand Prix.
- Sortie : 18 graines, dans l'ordre officiel V114.
- Les graines manquantes sont dérivées de SHA-256 à partir du nom de saison et du nom du Grand Prix.
- Toute graine fournie par l'appelant est conservée exactement.
- Les collisions entre graines générées sont évitées de façon déterministe.
- L'API est `POST /api/new-game/seeds`.
- La réponse indique l'origine de chaque graine et confirme qu'aucune simulation n'a été démarrée.

## Limites
Les graines ne créent ni chronos, ni carburant, ni distance, ni météo, ni stratégie. Elles ne rendent pas le contrat V117 complet et ne déverrouillent pas le lancement de saison.

## Tests
`python -m pytest -q V265/test_f1_season_seeds_v265.py`
