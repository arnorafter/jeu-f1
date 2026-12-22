# V176 — synchronized GPS + car_data overlays on Bahrain, Silverstone and Spa

## Scope
V176 processes six fastest valid qualifying laps per circuit on Bahrain, Silverstone and Spa: 18 laps total. The 2024 drivers are measurement references only, never substitutes for the game's 18 validated drivers or their six direct ratings.

## Source and method
- OpenF1 2024 workbook: `OpenF1_4_GP_2024_telemetrie.xlsx` (SHA-256 `d89f7c8e54ce52fa375432026928c88a6918b9f05c4f465253dd27a82b933e36`).
- Geometry workbook: `Calcul_geometrie_portions_18_circuits_v1.xlsx` (SHA-256 `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`).
- Geometry source archive: `Geometries_F1_sources.zip` (SHA-256 `3705434696af50c07e7aa695f104009b0a5e1b9040fde0fe1d15bb17a40b1396`).
- GPS is aligned to the corresponding centreline with a 300-point similarity fit. Car_data is interpolated to GPS positions only across gaps up to 0.75s. Each valid car_data interval is split by centreline distance across physical portions and allocated once.
- Gaps and implausible projected jumps are excluded and reported.

## Quality
- GPS alignment RMSE: Bahrain 6.42m, Silverstone 5.43m, Spa 4.93m.
- All 18 selected laps have at least 94.6% car_data interval coverage.
- 6 reference laps per circuit; these are not the game's 18 drivers.

## Important result: V174 medium-braking proxy fails
The geometry-derived "medium braking" bucket is not behaving like a braking bucket:
- Bahrain: brake active only 7.70% of bucket time, full throttle 90.06%.
- Silverstone: brake active only 6.46%, full throttle 80.67%.
- Spa: brake active 16.17%, full throttle 64.24%.

This confirms that the 50m geometry split is not a valid strong/medium braking classifier. It must not be used to calculate pilot seconds or to optimize coefficients. The strong-braking bucket also varies materially between circuits, so it needs event-level validation too.

The fast/slow corner and acceleration buckets remain diagnostic geometry groups, not validated driver-skill effects. V176 does not calculate pilot deltas, ranks or coefficient changes.

## Next step
Replace the provisional braking split with event-based brake/deceleration classification from synchronized car_data, and distinguish acceleration-out from relaunch using throttle/speed transitions after corner exits. Then repeat the validation across more continuous-telemetry circuits.

## Tests
`PYTHONPATH=. python -m pytest -q V176/test_f1_synchronized_overlays_v176.py`
