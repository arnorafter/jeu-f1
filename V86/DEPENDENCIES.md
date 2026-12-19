# V86 dependencies — recovery status (2026-12-19)

## Historical source recovery

The clean-checkout workflow now restores the historical runtime modules from the committed `F1_Race_Physics_V57_research_package.zip`. It validates the archive, verifies all seven required files, copies the modules to the import root, and places the official V53 roster beside the V86 tests. The malformed one-off archive under `RUNTIME/` is retained for audit but is no longer used.

## Verified test results

- GitHub Actions clean-checkout V86–V90 regression: **32 passed in 0.32s**.
- Historical V39–V60 regression in the working runtime: **222 passed in 2.60s**; V48 and V49 are excluded from this bounded run.
- No failures in either reported run.
- The 32-test GitHub run proves the dependency chain, 18-car V86 race tests, and V87–V90 controller/bridge/session tests execute together from a fresh checkout.

## Remaining integration work

1. Add authoritative per-car completed-lap counters to the V86 race result. The current V86 loop advances all active cars once per simulation lap, so it cannot produce genuine lapped-car state.
2. Connect those counters to V89's lapped-car release transition and test a race where at least one car is genuinely one lap down.
3. Continue the full race-control integration only after the above is verified.

No frozen sporting rules, scoring, or coefficients have been changed.
