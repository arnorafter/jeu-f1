# V86 dependencies — recovery status (2026-12-19)

## Historical source recovery

The historical source archives have now been located in the project's ChatGPT Library under `/F1_Management_Game/Dev/`:

- `F1_Race_Physics_V40_research_package.zip`
- `F1_Race_Physics_V41_research_package.zip`
- `F1_Race_Physics_V50_research_package.zip`
- `F1_Race_Physics_V51_research_package.zip`
- `F1_Race_Physics_V53_research_package.zip`

The V53 archive contains the full dependency chain required by the recovered layers, including:
`f1_race_physics_v39.py`, `f1_race_physics_v40.py`,
`f1_engine_reliability_v41.py`, `f1_integrated_physics_v41.py`,
`f1_race_field_v50.py`, `f1_driver_ai_v51.py`,
`f1_race_field_ai_v52.py`, `f1_official_driver_roster_v53.py`,
and `V53_official_driver_roster.csv`, together with targeted tests.

## Verification performed

From the extracted V53 package:
- Targeted historical dependency suite: **68 passed, 0 failed**.
- Broader available suite, excluding the expensive V48 integration test: **182 passed, 0 failed**.
- The complete unfiltered suite exceeded the execution time limit; no full-suite pass is claimed.

These are fresh executions in the recovery environment, not merely the historical test-log claims.

## Remaining repository integration

The source archives are recovered and tested, but the binary ZIP and extracted source files have **not yet been committed into this GitHub repository**. Do not treat this file as proof that the source payloads are already present on GitHub. The next integration step is to mirror the recovered source files into a versioned dependency directory and rerun V86–V89 against a clean checkout.

No frozen sporting rules or coefficients have been changed.
