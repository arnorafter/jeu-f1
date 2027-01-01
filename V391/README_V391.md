# V391 — adaptive temporal duel screening

V391 refines V390's fixed midpoint screen. For each source interval, it computes
the relative centre displacement of the designated attacker/defender pair and
subdivides until the linearly interpolated relative step is no greater than
half the smaller explicit vehicle width (at least two subdivisions).

All 18 streams receive identical timestamps. V389/V387 remain the oriented SAT
auditor. Widths and lengths remain caller-supplied; no vehicle dimensions,
track boundaries, corner curvature, dynamics or sporting rules are inferred.

This is still sampled screening under linear interpolation, not continuous-time
collision detection. Rotation between samples is estimated by V387 from the
refined centre path; no validated yaw telemetry is available. V390 is preserved.
