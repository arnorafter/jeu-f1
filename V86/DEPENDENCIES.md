# V86 dependencies — recovery status (2026-12-19)

## Historical source recovery

Original source archives have been located in the project Library under `/F1_Management_Game/Dev/`:
- `F1_Race_Physics_V40_research_package.zip`
- `F1_Race_Physics_V41_research_package.zip`
- `F1_Race_Physics_V50_research_package.zip`
- `F1_Race_Physics_V51_research_package.zip`
- `F1_Race_Physics_V53_research_package.zip`

The extracted V53 package includes the V39/V40/V41/V50/V51/V52/V53 modules and official roster CSV needed by the historical dependency chain.

## Fresh test results

- Historical dependency tests V39/V40/V41/V50/V51/V52/V53: **91 passed, 0 failed**.
- V87 controller: **5 passed**.
- V88 bridge: **5 passed**.
- V89 bridge after commit `122b462`: **5 passed**.
- No clean-checkout V86 18-car integration pass is claimed yet.

## Repository payload status

The original source modules and CSV are extracted and tested locally. A compact ZIP has been assembled as a conversation artifact, but the available GitHub connector cannot upload a local binary file reference. The ZIP and extracted historical modules have therefore **not yet been committed into this repository**. Do not treat this document as evidence that those files are present in the GitHub tree.

## Remaining integration work

1. Make the recovered historical modules available in the repository.
2. Run V86's 18-car race-engine tests from a clean checkout with those modules.
3. Connect V86's per-car completed-lap state to V87–V89. V86 currently records a common race-lap index per snapshot; V89's synthetic lapped-car tests do not establish full lapped-car integration.

No frozen sporting rules, scoring, or coefficients have been changed.
