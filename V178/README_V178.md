# V178 — validation event-based sur sept circuits

## Scope and sample
- 7 circuits, 42 qualifying reference laps (six fastest valid laps per circuit): Bahrain, Silverstone, Spa, Canada, Japan, Monza, Austria.
- 2024 drivers are measurement samples only. The game roster remains 18 drivers / 6 teams; no game pilot score is inferred.
- The V177 braking threshold of 22.2222 m/s² is reused unchanged on the four added circuits. It is not re-optimized.

## Quality gates
- GPS-to-centreline RMSE: 3.31–6.42m across all seven circuits.
- Mean car_data interval coverage: 97.49–99.12% per circuit.
- Four new raw-archive circuits pass: Canada, Japan, Monza and Austria.

## Global six-feature event volumes
- Strong braking: 9,998m; mean deceleration 29.64m/s².
- Medium braking: 17,039m; mean deceleration 12.38m/s².
- Fast corners: 40,659m; mean speed 248.0km/h.
- Slow corners: 17,615m; mean speed 137.4km/h.
- Acceleration out of corner: 6,070m; mean positive acceleration 4.18m/s².
- Acceleration relaunch: 49,198m; mean positive acceleration 4.91m/s².

The strong/medium braking separation and fast/slow speed ordering remain consistent across all seven circuits using the fixed V177 threshold.

## Family balance — diagnostic only
Using the current event definitions and measured distance volumes:
- Family 1 (strong braking + medium braking + acceleration out of corner): 33,107m, 23.55%.
- Family 2 (fast corners + slow corners + acceleration relaunch): 107,472m, 76.45%.
- Ratio family 2 / family 1: 3.245.

This imbalance is a diagnostic of exposure definitions, not a reason to alter frozen coefficients automatically. No family normalization is applied. The final formula must preserve the validated optimized coefficients unless explicitly authorized.

## Acceleration zone definition and caveat
- Acceleration out of corner: positive acceleration and mean throttle ≥60% within 250m after the nearest previous slow-corner portion.
- Acceleration relaunch: positive acceleration and throttle ≥95% within 120m after the nearest previous medium-corner portion.
- These are candidate zones. Canada and Japan have zero out-of-corner events under this definition; no values are imputed.

## Excluded data
- Abu Dhabi and Imola: GPS-to-geometry alignment RMSE >80m with available geometry source.
- Spain/Barcelona: RMSE 10.97m, above the 10m gate.
- Austin-labelled folder: session metadata identifies Miami.
- Brazil: raw car_data/location found only for sprint, not qualifying.
- Mexico, China, Zandvoort and Australia: no qualifying car_data in the available raw archive.
- Hockenheim and Nürburgring: no continuous qualifying GPS/car_data.

## Governance
No pilot lap-time deltas, rankings, game driver scores, coefficients or sporting rules are changed. This is a research validation layer only.

## Tests
`PYTHONPATH=. python -m pytest -q V178/test_f1_seven_circuit_event_validation_v178.py`
