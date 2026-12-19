# V86–V90 clean-checkout regression — 2026-12-19

## GitHub Actions
- Workflow: `V86 dependency regression`
- Run ID: `50487640628`
- Tested commit: `92383f8d612700353c40773f49162a4908f4b4af`
- Result: **SUCCESS**
- Runtime restoration: success
- Test suite: **32 passed in 0.32s**
- Included suites: V86 integrated 18-car race engine, V87 Safety Car controller, V88 bridge, V89 lapped-car release bridge, V90 race-control session.

## Historical source regression
Using the original V60 integrated archive recovered from the project Library, a bounded historical regression covering V39–V47 and V50–V60 (V48 and V49 excluded) completed with **222 passed in 2.60s**. The archive passed its ZIP integrity check.

## Scope and limitation
This confirms a reproducible clean-checkout dependency chain and the current V86–V90 adapter tests. It does not prove full lapped-car behavior in a live race: V86 still advances all active cars once per simulation lap and emits a shared lap index. The next technical task is to add authoritative per-car completed-lap counters before enabling V89 release in an end-to-end race.

No frozen sporting rules, scores, or validated coefficients were changed.
