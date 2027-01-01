"""V449 — connect the four-wheel track rule to the three-circuit duel pipeline.

The existing V446 swept gate remains responsible for continuous car-to-car
clearance. This layer adds the explicit four-wheel edge check to every sampled
frame where track widths are available. Unknown track edges are reported as
NOT_ASSESSABLE rather than silently treated as a pass or fabricated.
"""
from __future__ import annotations

from dataclasses import dataclass

from V446.three_circuit_continuous_duels_v446 import (
    CIRCUITS, CircuitDuelProbeV446, run_three_circuit_duel_probe_v446,
)
from V448.four_wheel_track_limits_v448 import (
    FourWheelTrackAuditV448, audit_four_wheel_track_limits_v448,
)


@dataclass(frozen=True)
class IntegratedDuelProbeV449:
    base_probe: CircuitDuelProbeV446
    wheel_audit: FourWheelTrackAuditV448 | None
    wheel_rule_status: str
    accepted: bool
    provenance: str = "V449_V446_CONTINUOUS_DUEL_PLUS_V448_FOUR_WHEEL_TRACK_RULE"


def run_integrated_duel_probe_v449(
    circuit_name: str, pass_side: str, *, sample_step_s: float = 0.5,
    max_subdivisions: int = 4096,
    wheelbase_m_by_car: dict[str, float] | None = None,
    axle_track_width_m_by_car: dict[str, float] | None = None,
) -> IntegratedDuelProbeV449:
    """Run a continuous duel and enforce the four-wheel rule when edge data exists."""
    base = run_three_circuit_duel_probe_v446(
        circuit_name, pass_side, sample_step_s=sample_step_s,
        max_subdivisions=max_subdivisions,
    )
    if not base.accepted:
        return IntegratedDuelProbeV449(base, None, "DUEL_GEOMETRY_REJECTED", False)

    if base.width_evidence == "centreline_candidate_widths_unknown":
        return IntegratedDuelProbeV449(
            base, None, "NOT_ASSESSABLE_TRACK_WIDTHS_UNKNOWN", False
        )

    duel_ids = {base.geometry_audit.attacker_id, base.geometry_audit.defender_id}
    if wheelbase_m_by_car is None or axle_track_width_m_by_car is None:
        return IntegratedDuelProbeV449(
            base, None, "NOT_ASSESSABLE_VEHICLE_DIMENSIONS_UNKNOWN", False
        )
    if set(wheelbase_m_by_car) != duel_ids or set(axle_track_width_m_by_car) != duel_ids:
        raise ValueError("V449 requires explicit dimensions for exactly the two duel cars")
    wheel_audit = audit_four_wheel_track_limits_v448(
        base.source_run, base.track_geometry, base.geometry_audit,
        wheelbase_m_by_car=wheelbase_m_by_car,
        axle_track_width_m_by_car=axle_track_width_m_by_car,
    )
    status = "PASS" if wheel_audit.sampled_rule_passed else "FAIL_TWO_OR_MORE_WHEELS_OUT"
    return IntegratedDuelProbeV449(
        base, wheel_audit, status,
        base.accepted and wheel_audit.sampled_rule_passed,
    )


__all__ = ["CIRCUITS", "IntegratedDuelProbeV449", "run_integrated_duel_probe_v449"]
