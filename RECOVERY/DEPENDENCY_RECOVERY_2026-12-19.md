# F1 engine dependency recovery — 2026-12-19

## Purpose
Make the historical runtime dependencies explicit and prevent another V86/V89 hand-off that claims a complete 18-car race while the imported modules are absent.

## Verified repository state
The default branch currently contains:
- V86 adapter, demo, tests, and dependency note.
- V87 Safety Car state machine and tests.
- V88 V86/V87 snapshot bridge and tests.
- V89 bridge extension for explicit lapped-car release and tests.
- F1_Race_Physics_V57_research_package.zip (archive present; binary contents have not yet been extracted or verified here).

## Runtime imports required by V86
The V86 engine imports these historical modules:
- f1_driver_ai_v51.py
- f1_race_field_v50.py
- f1_race_physics_v40.py
- f1_engine_reliability_v41.py
- f1_integrated_physics_v41.py

The V86 dependency note also requires:
- V53_official_driver_roster.csv

These source files are not currently present in the repository tree. V86 therefore cannot run from a clean checkout. Do not mark the 18-car integrated race as certified until the exact source files are restored and the full test suite is executed.

## Historical evidence recovered from project records
The project tracking workbook records:
- V40: lap-by-lap physical model for circuit, fuel, tyres, temperature, weather, engine/tyre modes, traffic and Safety Car; 19 dedicated tests reported.
- V41: ICE/Turbo/MGU-K/ECU health and wear, integrated with V40; weighting 40/25/20/15; 47 combined tests reported across V39–V41 in the later V41 record.
- V42: strategy optimizer connected to V40/V41; 57 tests reported across V39–V42.
- V62 regression log: 25 test files and 253 tests passed in the historical package environment, including V40, V41, V50, V51, V53 and V43 suites. This is historical evidence, not a result from the current GitHub checkout.

## Recovery policy
1. Preserve every historical version; never overwrite a validated module with a reconstructed approximation.
2. Recover the exact source files from the original V60 integrated research package or the corresponding archived V40/V41/V50/V51/V53 artifacts.
3. Verify SHA-256 against any available historical manifest before treating a recovered file as identical.
4. Add the exact dependencies to a dedicated versioned folder in this repository.
5. Run the V86 suite and then V87–V89 bridge/race-control suites from a clean checkout.
6. Only then update the project status to say a complete 18-car race with Safety Car integration is reproducible.

## Explicit non-claims
- The V57 ZIP has not been extracted or inspected in this recovery pass.
- No missing V40/V41/V50/V51/V53 source file has been recreated or substituted.
- No full 18-car race certification is claimed.
- No sporting rule, frozen coefficient, driver attribute, car balance, tyre allocation or Safety-Car-only rule is changed.
