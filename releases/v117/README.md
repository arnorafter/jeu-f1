# V117 — Qualifying pace assembly

V117 adds the technical bridge from the validated V116 free-practice handoff to the V115 qualifying classification and weekend engine.

For each of the 18 official cars, the module composes a qualifying lap from:
- a reference lap supplied by a circuit/telemetry calibration source;
- signed time deltas supplied for explicit pace components;
- a provenance source and audit note for every delta.

The chosen value of every setup parameter tested during practice is mandatory and must remain inside the engineer's post-practice interval. Repeated intervals remain narrowed by the V116 intersection logic.

## Boundaries deliberately preserved

V117 does not invent seconds-per-point coefficients, driver pace conversions, setup optima, reference lap times, telemetry, Q1/Q2/Q3, tie-breaks, or sporting rules. Test values are synthetic fixtures only. The module is an auditable calculation/assembly layer, not a substitute for missing calibration evidence.

## Validation

The local targeted regression suite passed **25 tests** across V117, V116 and V115, including full practice-to-qualifying-to-grid-to-race-to-championship integration. The broader checkout's legacy full discovery still has pre-existing missing-module import errors; it is not represented as a clean full-suite pass.

## Dependencies

V117 imports the V116 practice workflow and the V115 weekend pipeline. Keep those versioned sources and their existing dependencies together when assembling a runnable source tree. No existing release is overwritten.
