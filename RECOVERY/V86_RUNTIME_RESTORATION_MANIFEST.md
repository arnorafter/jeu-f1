# V86 runtime dependency restoration

The CI workflow restores the historical runtime modules from the already committed archive:

- Source: `F1_Race_Physics_V57_research_package.zip`
- Archive location: repository root
- Integrity: checked with Python `zipfile.testzip()` on every CI run
- Required files are verified by exact filename before tests start:
  - `f1_driver_ai_v51.py`
  - `f1_race_field_v50.py`
  - `f1_race_physics_v40.py`
  - `f1_engine_reliability_v41.py`
  - `f1_integrated_physics_v41.py`
  - `f1_official_driver_roster_v53.py`
  - `V53_official_driver_roster.csv`

The previous `RUNTIME/V86_RUNTIME_DEPENDENCIES_V39-V53.zip` was malformed in the repository and is no longer used by the workflow. The original source modules and prior research archives are preserved unchanged.

A successful CI run is required before claiming V86–V90 clean-checkout integration.
