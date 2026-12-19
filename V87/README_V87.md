# V87 — Safety Car control layer

V87 adds an isolated, deterministic race-control state machine for the existing V86 race engine.

## Scope delivered
- Explicit phases: GREEN, DEPLOYED, FORMING_QUEUE, QUEUED, SC_IN_THIS_LAP, RESTARTED.
- Stable queue ordering from supplied completed-lap counters and elapsed race time.
- Retired cars excluded from the active queue.
- Lapped-car release is an explicit race-control decision; no automatic unlapping.
- Safety Car call-in and restart are guarded by legal state transitions.
- Overtaking remains prohibited through the call-in phase and is restored only on restart.
- No VSC, no new sporting scoring or lap-time coefficients.

## Integration boundary
The controller is deliberately separate from V86. V86 currently supplies a Boolean Safety Car lap flag and has no spatial positions or safety-car pace model. This controller therefore requires the host race loop to provide authoritative per-car completed laps and cumulative elapsed time. It does not pretend to model track geometry, physical compression distance, blue-flag timing, pit-exit closure, or leader-to-Safety-Car gap.

## Tests
Five deterministic unit tests are supplied for ordering, retirement filtering, explicit lapped-car release, guarded call-in/restart, and invalid transitions. They must be executed in the project runtime together with the existing V86 suite before this layer is considered fully integrated or counted toward global progress.

## Frozen-rule governance
No frozen game rule, validated coefficient, team/car balance, driver attribute, tyre allocation, pit-time split, scoring system, or Safety-Car-only decision has been changed. The 2026 FIA Sporting Regulations are reference material only; the game's already-approved rules remain authoritative.
