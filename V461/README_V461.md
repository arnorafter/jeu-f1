# V461 — animation des événements de course live

## Interface livrée

La page V261 contient une zone de rediffusion animée réutilisant le même cadrage pour les événements :
- dépassement confirmé : approche, attaque et passage ;
- incident de course : mise en scène visuelle de l'incident signalé par V373 ;
- défense réussie : état visuel prévu pour un événement de duel explicite `DUEL_DEFENDED`.

Les pilotes et équipes sont recherchés dans le classement courant ; les animations ne changent jamais le classement, les temps ou les décisions sportives.

## Limite importante

Le moteur V261/V101 n'émet actuellement pas encore d'événement `DUEL_DEFENDED` : la fonction d'affichage est prête, mais elle ne sera déclenchée qu'après raccordement d'une vraie issue de duel. Les données V458/V459 disponibles certifient l'audit de roues et la géométrie échantillonnée, pas le succès ou l'échec d'une attaque. Elles ne doivent pas être détournées pour inventer une défense ou un dépassement raté.

Les incidents V373 peuvent déclencher leur animation à partir des événements existants, mais la scène reste une représentation 2D stylisée et non une reconstruction physique image par image.

## Tests

`python -m pytest -q V461/test_live_overtake_replay_v461.py V461/test_live_duel_replay_states_v461.py`
