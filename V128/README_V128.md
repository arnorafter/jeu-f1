# V128 — pont strict Nouvelle partie vers le moteur dynamique V127

## Rôle

V128 prend le payload complet et explicite du constructeur V117, qui valide
les 18 pilotes, leurs données de course, les 18 distances/tours, la météo,
les arrêts et les stratégies slick. Il prépare ensuite les mêmes plans pour
le moteur incidentiel V127.

## Safety Car : aucune programmation historique ou fixe

Le pont refuse tout plan Safety Car préprogrammé et toute liste
`safety_car_laps` non vide. Les événements de course ne peuvent entrer que
par le contexte physique courant V127, à travers les deux dépendances
obligatoires fournies par l'appelant :
- `incident_source_factory(gp)`
- `safety_car_policy_factory(gp)`

V128 n'a aucun défaut de production, aucun taux d'incident, seuil, durée,
règle de panne ou décision Safety Car implicite. Les scénarios historiques
et synthétiques restent hors de cette chaîne.

## Fonctions

- `prepare_dynamic_season_inputs_v128(payload)` : valide les 18 plans et
  refuse les Safety Cars préprogrammées. Aucun callback et aucune simulation.
- `bind_dynamic_policies_v128(...)` : exige les deux factories explicites
  et les lie aux 18 plans V127.
- `run_dynamic_season_v128(...)` : lance uniquement avec les callbacks
  explicitement fournis par l'appelant.

L'API web expose seulement le précontrôle via
`POST /api/new-game/validate-dynamic-season-inputs`. La réponse indique que
la liaison des politiques reste obligatoire et que la simulation n'a pas
démarré.

## Tests

`python -m pytest -q V128/test_f1_dynamic_season_bridge_v128.py`

Les fixtures de 5 tours et les callbacks déterministes sont réservés aux tests.
Ils ne sont pas des réglages par défaut et ne sont jamais chargés par le jeu.
