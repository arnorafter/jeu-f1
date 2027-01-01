# V390 — midpoint screening of two-car duels

V390 adds one linearly interpolated midpoint between each adjacent pair of
synchronized V377 samples for every car, then delegates the two-car oriented
rectangle SAT audit to V389/V387.

Purpose: detect a collision that occurs at the midpoint even when both supplied
endpoints are clear. It does not claim continuous-time collision detection:
an event may still occur between the source endpoints and midpoint. The
interpolation is a screening assumption, not a validated vehicle dynamics
model. No dimensions, widths, track curvature, coefficients or sporting rules
are inferred or changed.

The audit remains restricted to the explicitly requested attacker/defender
pair. Other cars are interpolated only to preserve the complete synchronized
18-car run contract.
