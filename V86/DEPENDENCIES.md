# V86 dependencies and execution

V86 is an additive adapter over the V39–V60 research codebase. It does not duplicate or modify those validated historical modules.

Required sibling files from the V60 integrated research package:
- f1_driver_ai_v51.py
- f1_race_field_v50.py
- f1_race_physics_v40.py
- f1_engine_reliability_v41.py
- f1_integrated_physics_v41.py
- V53_official_driver_roster.csv

Execution:
1. Extract the existing F1_Race_Physics_V60_integrated_research_package.zip.
2. Place the files in this V86 folder alongside the dependency modules listed above.
3. Run: python -m unittest -v test_f1_integrated_race_engine_v86.py
4. Run: python run_v86_integrated_demo.py

The 60-lap demonstration uses synthetic circuit, lap-time, weather and pit-lane inputs. It is not a calibrated Grand Prix prediction.