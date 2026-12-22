# V174 — six exclusive geometry-demand volumes across the 18 circuits

## Scope
V174 turns the existing 18-circuit geometric portion workbook into a six-feature exposure matrix aligned with the game's six direct driver characteristics. It uses the game's 18-driver roster as the target; 2024 telemetry drivers are not substituted.

## Source and coverage
- Source: `Calcul_geometrie_portions_18_circuits_v1.xlsx`
- SHA-256: `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`
- 18 circuits, 1,455 successive geometric portions, 15,901 geometry points.
- Centreline geometry is sourced from TUMFTM or bacinger GeoJSON; circuit-specific quality warnings are retained in the JSON.

## Six exclusive categories
1. Strong braking — brake-zone portion tied to nearest upcoming tight turn with radius under 50 m.
2. Medium braking — brake-zone portion tied to nearest upcoming tight turn with radius 50–100 m.
3. Fast corner — source geometry category 250–1,000 m radius.
4. Slow corner — source geometry category under 80 m radius.
5. Acceleration out of corner — traction-zone portion after a tight turn under 50 m radius.
6. Acceleration relaunch — traction-zone portion after a tight turn with radius 50–100 m.

The source's geometry flags estimate braking 160 m upstream and traction 120 m downstream of points with radius under 100 m. A portion is assigned once only: fast/slow corner first, then braking, then traction. Straight/medium-corner portions outside these zones remain unassigned.

## Global geometric exposure
- Strong braking: 19,612.727 m
- Medium braking: 21,871.522 m
- Fast corners: 16,888.619 m
- Slow corners: 11,270.847 m
- Acceleration out of corner: 5,485.368 m
- Acceleration relaunch: 7,954.668 m
- Total exclusive feature exposure: 83,083.750 m (90.09% of 92,221.492 m total centreline distance).

## Family-balance diagnostic
- Family 1 (strong braking + medium braking + acceleration out of corner): 46,969.616 m, 56.53% of classified volume.
- Family 2 (fast corners + slow corners + acceleration relaunch): 36,114.133 m, 43.47%.
- Raw ratio: 1.3006. Equal-volume diagnostic factors would be 0.768883 for family 1 and 1.300588 for family 2.
- These factors are diagnostic only. They are not pilot coefficients and are not applied to the validated formula.

## Important limits
This is a geometry-derived candidate decomposition, not measured braking force, deceleration, throttle or corner speed. The 50 m strong/medium split is provisional and must not be described as a validated physical threshold. The six exact game-driver score values are not in the current V19 12-trait profile source. Therefore V174 calculates no pilot seconds, ranks or coefficients and changes no frozen game parameter.

## Tests
`PYTHONPATH=. python -m pytest -q V174/test_f1_six_feature_geometry_demand_v174.py`
