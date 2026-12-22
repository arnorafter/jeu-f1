# V173 — global demand audit over the 18 championship circuits

## Scope
V173 consolidates the V62 circuit-demand evidence for the 18-GP calendar. It is intentionally season-wide, not a set of independent per-circuit optimizations.

## Evidence coverage
- 13 circuits: continuous telemetry, including brake-active and full-throttle distance percentages.
- 3 circuits: aggregate-only telemetry (Silverstone, Spa, Bahrain). Time percentages are retained as time indicators; no distance is reconstructed.
- 2 circuits: no telemetry assigned (Hockenheim, Nürburgring).

The 18 reference circuit lengths sum to 92,268 m.

## Global sums
- Continuous telemetry (13 circuits): 10,193.008 m brake-active distance; 26,913.273 m full-throttle distance.
- Geometry-only estimates over all 18 circuits: 42,830.933 m estimated braking zones; 37,271.529 m estimated traction zones.

The geometry estimates are not measurements. They remain separate from telemetry-derived distances.

## Six direct pilot characteristics
The current V19 roster workbook contains 12 general attributes, not the six direct lap-time scores (FP, FM, VR, VL, AP, AM). The historical V4 chronometric workbook is explicitly exploratory and uses a four-part proxy, not the final six-characteristic method. V173 therefore does not calculate pilot seconds, ranks or optimized coefficients.

The available V62 aggregates do not distinguish:
- strong vs medium braking, or braking performance vs braking mastery;
- fast vs slow corner exposure using curvature aligned to speed;
- full-throttle acceleration vs corner-exit relaunch, or acceleration performance vs mastery.

## Tests
`PYTHONPATH=. python -m pytest -q V173/test_f1_global_18gp_demand_audit_v173.py`
