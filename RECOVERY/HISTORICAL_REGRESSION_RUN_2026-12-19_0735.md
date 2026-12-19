# F1 — fresh historical regression run (2026-12-19, 07:35 Europe/Paris)

## Result

- **182 passed, 0 failed, 0 errors**
- Runtime: 10.84 seconds
- Python: 3.13.5
- pytest: 9.0.2
- Command: `python -m pytest -q` against the extracted V39–V53 historical work package, explicitly excluding `test_f1_integrated_strategy_v48.py`.

## Suites executed (15)

- `test_f1_driver_ai_v51.py`
- `test_f1_dynamic_strategy_v49.py`
- `test_f1_engine_reliability_v41.py`
- `test_f1_integrated_physics_v41.py`
- `test_f1_official_driver_roster_v53.py`
- `test_f1_race_event_v43.py`
- `test_f1_race_field_ai_v52.py`
- `test_f1_race_field_v50.py`
- `test_f1_race_physics_v39.py`
- `test_f1_race_physics_v40.py`
- `test_f1_strategy_physics_v42.py`
- `test_f1_tyre_lifecycle_v44.py`
- `test_f1_tyre_strategy_comparison_v47.py`
- `test_f1_weekend_tyre_control_v45.py`
- `test_f1_wet_weather_tyre_v46.py`

## Exclusion and warning

The historical V48 optimizer suite was excluded; this report does not claim it passed. Pytest emitted one cache-permission warning when trying to write `.pytest_cache`; it did not affect test execution or results. A separate spreadsheet-runtime startup warning was emitted by the environment after pytest; pytest itself returned exit code 0.

## Interpretation

This is a fresh, reproducible regression result for the recovered V39–V53 package. It raises confidence in the historical physics, tyre, engine, race-event, strategy and driver-AI modules. It does **not** by itself complete or validate the current V86–V90 integrated race-control block, does not calibrate real circuits, and does not justify increasing the global project progress reference from 61%.

No frozen sporting rules, driver ratings, chassis/engine parameters, compatibility values, ballast, scoring, weighting or validated coefficients were changed.
