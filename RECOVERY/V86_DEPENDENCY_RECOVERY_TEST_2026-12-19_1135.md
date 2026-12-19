# V86 dependency recovery — execution evidence (2026-12-19, 11:35 CET)

## Source recovery

Recovered from the project Library folder `/F1_Management_Game/Dev/` and materialized into the current working runtime:

- `F1_Race_Physics_V40_research_package.zip` (18,958 bytes)
- `F1_Race_Physics_V41_research_package.zip` (27,726 bytes)
- `F1_Race_Physics_V50_research_package.zip` (252,407 bytes)
- `F1_Race_Physics_V51_research_package.zip` (111,530 bytes)
- `F1_Race_Physics_V53_research_package.zip` (144,342 bytes)

V53 was extracted to `/mnt/data/f1_recovery_archives/V53/F1_V52_work/`. It contains the historical runtime modules from V39 through V53, including V40 physics, V41 engine reliability, V50 pit model, V51 driver AI and V53 official roster import.

## Executed tests

A targeted regression command was run against the recovered V53 package, excluding the slow V48 strategy optimizer suite:

```
python -m pytest -q \
  test_f1_race_physics_v39.py test_f1_race_physics_v40.py \
  test_f1_engine_reliability_v41.py test_f1_integrated_physics_v41.py \
  test_f1_strategy_physics_v42.py test_f1_race_event_v43.py \
  test_f1_tyre_lifecycle_v44.py test_f1_weekend_tyre_control_v45.py \
  test_f1_wet_weather_tyre_v46.py test_f1_tyre_strategy_comparison_v47.py \
  test_f1_race_field_v50.py test_f1_driver_ai_v51.py \
  test_f1_race_field_ai_v52.py test_f1_official_driver_roster_v53.py
```

**Result: 161 passed in 2.17 seconds.**

A broader invocation including V48 and V49 did not complete within the 300-second execution limit. It is not counted as a pass.

## Remaining integration gap

The V53 source archive is recovered and the historical dependency regression is reproducible in this runtime. However, the V86 source and test files are still only in the GitHub repository, not in this local test workspace. Therefore this run does not claim a clean-checkout V86 18-car physical integration test.

The source archives have not yet been added to the GitHub tree. The next concrete step is to transfer the recovered source payload into GitHub, then run V86 tests from a clean checkout with all imports resolved. The V86/V87–V89 per-car completed-lap and Safety Car integration still requires a genuine end-to-end test.

No frozen sporting rules, scoring, or coefficients were changed.
