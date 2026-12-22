# V175 — cross-check geometry demand against observed telemetry

## Scope and sources
V175 compares the V174 exclusive geometry exposure ratios against circuit-level 2024 qualification telemetry for the 13 circuits with continuous data. The 2024 drivers are only the measurement sample; they are not substituted into the game's 18-driver roster.

Source files:
- Geometry: `Calcul_geometrie_portions_18_circuits_v1.xlsx` (SHA-256 `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`).
- Telemetry: `Calibration_empirique_F1_donnees_reelles_v2.xlsx`, sheet `Télémétrie brute 13` (SHA-256 `720a3aebfbdbf94a5abd6075662776e811794b156399d34d12c8b1c4610bf7ac`).

## Results (n = 13 circuits)
- Geometry braking exposure vs measured brake-active distance: Pearson r = -0.0471, p = 0.8786; Spearman r = -0.0879, p = 0.7752.
- Geometry acceleration exposure vs measured full-throttle distance: Pearson r = +0.4705, p = 0.1047; Spearman r = +0.3956, p = 0.1809.

Neither relationship is statistically clear in this 13-circuit sample. In particular, the braking geometry proxy has essentially no linear relationship with measured brake-active distance. The acceleration proxy trends positive but remains uncertain at this sample size.

## Decision
Do not calibrate driver seconds or optimized coefficients from these geometry-only volumes. The geometry flags and telemetry indicators have different operational definitions. The next valid step is synchronized GPS/car_data event segmentation and then a separate join to the exact six direct game-driver scores.

Bahrain, Silverstone and Spa have aggregate-only indicators and are excluded from this correlation. Hockenheim and Nürburgring have no continuous telemetry and are also excluded. No missing data is imputed.

## Tests
`PYTHONPATH=. python -m pytest -q V175/test_f1_geometry_telemetry_crosscheck_v175.py`
