# V86 dependencies — recovery status (2026-12-19)

## Historical source recovery

Original source archives are available in the project Library under `/F1_Management_Game/Dev/`:
- `F1_Race_Physics_V40_research_package.zip`
- `F1_Race_Physics_V41_research_package.zip`
- `F1_Race_Physics_V50_research_package.zip`
- `F1_Race_Physics_V51_research_package.zip`
- `F1_Race_Physics_V53_research_package.zip`

The V53 package includes the V39/V40/V41/V50/V51/V52/V53 modules and official roster CSV needed by the historical dependency chain. These archives were successfully materialized and V53 extracted into the current runtime at `/mnt/data/f1_recovery_archives/V53/F1_V52_work/`.

## Fresh test results

- Targeted V39/V40/V41/V42/V43/V44/V45/V46/V47/V50/V51/V52/V53 regression: **161 passed in 2.17s**.
- This targeted run deliberately excludes V48 and V49; a broader run including those suites exceeded the 300-second execution limit and is not counted as passed.
- V87 controller: **5 passed** (previously recorded).
- V88 bridge: **5 passed** (previously recorded).
- V89 bridge: **5 passed** (previously recorded).
- No clean-checkout V86 18-car integration pass is claimed yet.

## Repository payload status

The source archives are recovered in the Library and current runtime, but the original archives and extracted source modules are **not yet committed into this repository**. The repository currently has V86–V90 adapters but not their historical V39–V53 import dependencies. Do not treat local extraction or the test result above as evidence that those files are present in the GitHub tree.

## Remaining integration work

1. Transfer the recovered historical modules and roster CSV into the GitHub repository.
2. Run V86's 18-car race-engine tests from a clean checkout with all imports resolved.
3. Connect V86's per-car completed-lap state to V87–V89. V86 currently records a common race-lap index per snapshot; V89's synthetic lapped-car tests do not establish full lapped-car integration.

No frozen sporting rules, scoring, or coefficients have been changed.
