# V377 — time-based lateral motion

V377 adds a non-breaking lateral-motion layer beside the V161 longitudinal
solver. It accepts a timestamped lateral target timeline and an explicit
per-car maximum lateral speed. Targets are linearly interpolated in time;
actual offset moves toward that target at the supplied speed cap.

Convention: positive offset is right of travel direction; negative is left
(V375). The output preserves each V161 timestamp, distance and speed.

## Boundaries

- No racing line or target is inferred.
- No vehicle width, lateral acceleration, track width or track limit is assumed.
- The speed cap is a caller-provided scenario input, not a validated F1 rule.
- The output is a synchronized lateral time series. It is not yet a full
  collision solver and does not certify that two car envelopes cannot overlap.
- V161 and frozen sporting rules remain unchanged.

Run tests from repository root:

```bash
PYTHONPATH=. python -m unittest V377.test_lateral_motion_v377 -v
```
