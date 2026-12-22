# V171 — source contract for the 18 game drivers

## Purpose
V171 creates a strict, versioned source contract immediately before the lap-time driver-characteristics calculation. It is not a qualification-characteristic implementation.

## Target grid
The target is the game's own 18 drivers: six teams × three drivers. The 2024 telemetry drivers are instrumentation references only and are never substituted into the game grid.

## Six direct lap-time characteristics
- braking performance
- braking mastery
- fast-corner performance
- slow-corner performance
- acceleration performance
- acceleration mastery

## Source audit findings
- The current pilot profile CSV has 12 general profile traits per driver, not the six direct lap-time scores.
- The six direct scores have therefore not been populated, inferred, or joined in V171.
- The V66 18-circuit dossier classifies 13 circuits with continuous telemetry evidence, 3 with aggregate-only indicators, and 2 without assigned telemetry.
- V66 marks all 18 circuits race_sim_ready=false; telemetry presence is not equivalent to race-simulation readiness.
- The 14 December V4 workbook explicitly labels its geometry-based coefficient exercise as non-validated exploratory work. It is not treated as the final six-trait optimized formula.

## Guardrails
No synthetic values, no substitution from 2024 drivers, no re-derivation from the 12 general traits, and no edits to frozen coefficients, car values, tyres, traffic, sporting rules, or V86. The qualification characteristic remains untouched.

## Tests
PYTHONPATH=. python -m pytest -q V171/test_f1_driver_circuit_source_audit_v171.py
