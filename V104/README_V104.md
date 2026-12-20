# V104 — UI-ready championship dashboard data

V104 projects an already-calculated V103 season into a deterministic JSON
contract for a future game interface.

## Payload
- Round order and per-GP 18-car official classifications.
- Driver and constructor championship tables from V96.
- Points totals cross-check between drivers and teams.
- Per-round active Safety Car laps and transition trace.
- Pit-stop count per round.

## Guarantees
- No race, points or championship calculations are repeated or changed.
- No internal mutable physics state is exposed.
- JSON serialization is deterministic, UTF-8 friendly and rejects NaN/Infinity.
- A schema version is included for future UI compatibility.

## Tests
`python -m pytest -q V104/test_f1_season_dashboard_v104.py`
