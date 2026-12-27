# V123 — OpenF1 historical race-reference adapter

## Inputs

- `data/openf1-race-2024.zip`, collected from the public OpenF1 API by V121.
- Only sessions with `session_name == "Race"` are included. Sprint sessions are excluded even though the OpenF1 source marks them with `session_type == "Race"`.

## Derived descriptive fields

Per matched game GP, V123 derives:
- valid lap-time median and 10th/90th percentile across valid on-track laps (pit-out laps excluded; invalid duration bounds excluded);
- fastest valid lap and observed maximum lap number;
- driver count;
- tyre compound and stint-length summaries;
- pit duration fields when those fields exist in the source;
- weather medians where present;
- counts/examples of Safety Car messages, with VSC messages counted separately.

These are descriptive 2024 references. Message counts are not converted into game Safety Car probabilities or event schedules.

## Integration path

`V117` attaches the reference to each `GrandPrixPlanV103`.
`V103` carries the metadata through race and season results.
`V104` publishes it alongside each round.
`V111` serves it from `GET /api/new-game/race-reference`.
`V113` displays it on the new-game screen.

## Explicit non-interference

V123 does not write or override game race distance, base lap times, initial fuel, tyre degradation, pit-lane loss, race weather, Safety Car probability, engine/car/driver ratings, setup optimums, points or any validated coefficient. The metadata is not fed into the V91 physics calculation. It is an empirical reference for player/engineer context and future calibration work only.

The 2024 calendar supplies 16 matched circuits. Hockenheim and Nürburgring are retained as explicit `no_2024_historical_reference` entries; their approved simplified geometry profiles remain in force. No telemetry is fabricated for them.

## Rebuild and tests

```bash
python -m unittest discover -s V123 -p "test_*.py" -v
python V123/f1_historical_race_reference_v123.py
```


## Affichage historique dans Nouvelle partie — V267

Le formulaire Nouvelle partie affiche maintenant, pour les 16 GP disposant d'une référence OpenF1 2024, la médiane des numéros de tours observés (observed_race_laps_median). Cette donnée est explicitement étiquetée comme repère historique 2024. Elle ne remplit pas le champ race_laps, ne définit pas la distance du championnat et ne modifie aucun plan de course. Hockenheim et Nürburgring restent sans référence 2024, sans extrapolation.
