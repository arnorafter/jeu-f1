# V86 dependencies — recovery status (2026-12-19)

## Historical source recovery

The historical runtime modules are preserved in the original project archives in the Library. The repository already contains the complete earlier archive `F1_Race_Physics_V57_research_package.zip`, which includes the exact V39/V40/V41/V50/V51/V53 modules required by V86.

The CI workflow now reads that committed archive directly, checks its ZIP integrity, verifies every required module is present, and copies the original files into the runtime import root. It no longer relies on the separately assembled `RUNTIME/V86_RUNTIME_DEPENDENCIES_V39-V53.zip` payload, which was malformed in the GitHub repository.

## Fresh test results

- Historical targeted regression previously recorded: **161 passed in 2.17s** (V48/V49 excluded from that bounded run).
- V87 controller: **5 passed** (previously recorded).
- V88 bridge: **5 passed** (previously recorded).
- V89 bridge: **5 passed** (previously recorded).
- V86 clean-checkout integration is **pending the new GitHub Actions run**. No pass is claimed until the workflow finishes successfully.

## Remaining integration work

1. Confirm the clean-checkout V86–V90 regression passes using the committed V57 source archive.
2. Connect V86 per-car completed-lap state to V87–V89. V86 currently records a common race-lap index per snapshot; synthetic lapped-car tests do not establish full lapped-car integration.

No frozen sporting rules, scoring, or coefficients have been changed.
