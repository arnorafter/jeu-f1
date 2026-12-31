# V383 — integrated overtake audit with simple point envelopes

V383 combines the V382 longitudinal pass verification with a full-timeline
geometric occupancy audit.

## Representation choice

Each car is represented by its centre point in Frenet coordinates:
(longitudinal distance around the circuit, lateral offset). Every car uses the
same caller-supplied circular envelope radius. A pair is flagged when the
distance between the two centre points is less than twice that radius.

This intentionally avoids per-car vehicle length and width inputs. The radius
is a single scenario parameter, not a claimed real-world F1 dimension. It can
be calibrated later against the game's visual scale and desired spacing.

## What V383 checks

- All 18 cars and all 153 pairs at every synchronized timestamp.
- Longitudinal distance wraps around the circuit.
- The V382 side-by-side gap and exit-lead conditions.
- Circular-envelope proximity throughout the complete manoeuvre, not only at
  the final frame.
- Overall acceptance requires both a passed longitudinal test and no detected
  circular-envelope overlaps.

## Limits

This is a simple geometric screening model, not a physical collision solver.
A circle is deliberately easy to compute but does not model a long, narrow car
body, yaw, rotation, suspension, track edges, or contact forces. A flagged
overlap means the simplified envelopes intersect; it is not proof of actual
body contact. A clear audit means no overlap was detected under the chosen
radius and coordinate model.

No sporting threshold, car dimension, or radius is hard-coded as a validated
F1 constant. The caller supplies the shared radius and V382 criteria.
