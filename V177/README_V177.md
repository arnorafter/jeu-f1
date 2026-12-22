# V177 — event-based braking and acceleration segmentation

## Scope
V177 reuses the 18 synchronized reference laps from V176 (six fastest valid qualifying laps on Bahrain, Silverstone and Spa). 2024 drivers remain measurement samples only; the game's 18-driver roster and six direct scores are not replaced.

## Event-based braking
- A centered ~1.0s window is built around each car_data interval.
- The window is valid only when it spans 0.75–1.25s and contains no internal telemetry gap >0.75s.
- Brake-active means at least half the samples in that window have brake >0.
- Positive deceleration values in brake-active windows are split at their pooled 75th percentile: 22.2222 m/s². The top quartile is strong braking; the rest is medium braking.
- This is a sample-relative separation, not a validated physical threshold.

Global measured braking volumes across the 18 laps:
- Strong braking: 4,364 m; duration 66.9s; mean deceleration 28.08 m/s².
- Medium braking: 8,380 m; duration 173.4s; mean deceleration 12.19 m/s².

The strong/medium separation is now based on actual brake and speed behaviour, rather than the V174 50m geometry split.

## Corner and acceleration events
Fast/slow corner labels still use the existing geometric portion classes, while speed and throttle are measured from car_data:
- Fast corners: 17,104 m, mean speed 244.2 km/h.
- Slow corners: 8,743 m, mean speed 130.8 km/h.

Acceleration out-of-corner and relaunch still use the V174 post-corner geometry zones plus measured positive acceleration and throttle transitions. This exposes a weakness: Silverstone yields only 16.0 m of acceleration-out-corner events across six laps, while relaunch yields 2,550 m. The 50m geometry split is therefore too restrictive or poorly aligned for that feature and must be refined before chrono use.

## Coverage and limits
- 3 circuits, 18 laps.
- GPS-to-centreline RMSE: 4.93–6.42m.
- Mean car_data interval coverage: 97.5% or better on each circuit.
- 45.8 km of the 106.2 km integrated car_data distance is assigned to the six feature categories; straights and non-event intervals remain unassigned.
- No game pilot seconds, ranks, coefficients or rules are calculated or changed.

## Next step
Refine acceleration-out versus relaunch from the measured throttle/speed transitions after corner exits, then expand this event-based method to the other circuits with continuous raw GPS/car_data.

## Tests
`PYTHONPATH=. python -m pytest -q V177/test_f1_event_based_six_features_v177.py`
