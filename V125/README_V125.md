# V125 — Safety Car QA scenarios and historical reference separation

## Non-negotiable data boundary

**Historical Safety Cars from V124 are test/reference observations only. They are never replayed as game events.** V125's historical loader exposes read-only samples for aggregate QA and calibration analysis. It deliberately has no method to convert a historical sample into V98/V102/V103 production inputs.

The 2024 deployment laps, call-in laps, durations and incident IDs must not be copied into a playable season. No player-facing calendar or production game configuration may import the V124 event list.

## Synthetic engine QA

The V125 bridge creates reproducible synthetic Safety Car scenarios from a seed and runs them through V102 for engine regression. Different seeds produce different deployment/duration combinations. The sampling is uniform test-fixture generation only; it is **not** a proposed game probability model and is not calibrated to historical frequency. The fixture reserves distinct deployment, queue, call-in and restart laps so it exercises the current V98 state sequence.

This test harness is not called by the production season builder. It must not be enabled as a gameplay default.

## Production behavior still to design

The actual game needs a separate incident/event model that decides whether an incident warrants a Safety Car during the race, using game-state inputs and approved game rules. Historical samples can later inform aggregate plausibility checks, never event-by-event replay. No probability, incident threshold or new sporting rule is introduced by V125.

V102 currently activates the Safety Car physics flag for supplied lap intervals. It does not yet implement full field compression, Safety Car vehicle pace, overtaking geometry or restart reordering. The QA tests validate the existing supported behavior only.

## Tests

```bash
PYTHONPATH=runtime:V91:V92:V94:V95:V96:V98:V99:V101:V102:V103:V124:V125 python -m unittest discover -s V125 -p "test_*.py" -v
```

Workflow: `.github/workflows/v125-safety-car-engine-bridge.yml`.
