# V392 — conservative swept clearance

V392 adds a conservative broad-phase bound over each original synchronized interval.
Each vehicle is enclosed by a circle of radius half its supplied rectangle diagonal.
If the minimum distance of the linearly interpolated relative-centre segment from
the origin is strictly greater than the sum of these radii, the interval is
certified clear under that centre-path interpolation. Otherwise it is unresolved.

Unresolved is deliberately not called a collision: the bound may be conservative.
This handles arbitrary rectangle yaw because the enclosing circle is rotation
invariant. It does not validate curved centre paths between samples, acceleration,
track boundaries, or physical dimensions; all dimensions remain caller-supplied.
The V391 sampled SAT audit is retained alongside the interval classification.
