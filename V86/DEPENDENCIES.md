# V86 dependencies and execution status

V86 is an additive adapter over the V39–V60 research codebase. It imports the exact historical modules listed below; they must be restored, not approximated.

## Required source files
- f1_driver_ai_v51.py
- f1_race_field_v50.py
- f1_race_physics_v40.py
- f1_engine_reliability_v41.py
- f1_integrated_physics_v41.py
- V53_official_driver_roster.csv

## Current checkout status
The files above are not present in the current GitHub tree. The V86 adapter therefore does not run from a clean checkout at this point. The repository has a V57 ZIP archive, but its binary contents have not yet been extracted or verified. The V60 integrated package referred to in earlier notes is not present in the current tree.

See ../RECOVERY/DEPENDENCY_RECOVERY_2026-12-19.md for the verified inventory, historical test evidence and recovery policy.

## Once the exact historical files are restored
1. Place the files in the V86 runtime folder (or install them as a clearly versioned shared package).
2. Run: python -m unittest -v test_f1_integrated_race_engine_v86.py
3. Run: python run_v86_integrated_demo.py
4. Run all V87, V88 and V89 tests from a clean checkout.
5. Record the exact commit, dependency hashes and test output.

The 60-lap demonstration uses synthetic circuit, lap-time, weather and pit-lane inputs. It is not a calibrated Grand Prix prediction.

## Certification rule
Do not claim a complete 18-car race with integrated Safety Car certification until the V86 runtime dependencies are restored and the full race test is executed successfully. The V87–V89 race-control adapter tests alone do not satisfy this requirement.
