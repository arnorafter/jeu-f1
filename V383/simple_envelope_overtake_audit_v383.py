"""V383 — integrated overtake verification with simple circular point envelopes.

Each car is represented by its centre point in Frenet coordinates
(longitudinal distance, lateral offset). A single caller-supplied radius is
used for every car. This avoids per-model vehicle dimensions and keeps the
screening geometry deliberately simple.

The circle is a conservative occupancy proxy, not a physical contact solver:
it has no yaw, rotation, body shape, suspension, or track-boundary model.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from typing import Tuple

from V380.continuous_lateral_motion_v380 import ContinuousLateralRunV380
from V381.overtake_phase_coordinator_v381 import OvertakeTargetRunV381
from V382.overtake_longitudinal_verification_v382 import (
    OvertakeLongitudinalVerificationV382,
    verify_overtake_longitudinal_outcome_v382,
)


@dataclass(frozen=True)
class PointEnvelopeOverlapV383:
    timestamp_s: float
    car_a: str
    car_b: str
    centre_distance_m: float
    required_clearance_m: float


@dataclass(frozen=True)
class SimpleEnvelopeAuditV383:
    checked_timestamps: int
    checked_pairs_per_timestamp: int
    envelope_radius_m: float
    overlaps: Tuple[PointEnvelopeOverlapV383, ...]
    provenance: str = "FRENET_CENTRE_POINTS_WITH_SHARED_CIRCULAR_ENVELOPE"


@dataclass(frozen=True)
class IntegratedOvertakeAuditV383:
    longitudinal: OvertakeLongitudinalVerificationV382
    envelope: SimpleEnvelopeAuditV383
    envelope_clear: bool
    accepted: bool
    provenance: str = "INTEGRATED_LONGITUDINAL_AND_SIMPLE_ENVELOPE_AUDIT"


def audit_simple_point_envelopes_v383(
    run,
    *,
    envelope_radius_m: float,
) -> SimpleEnvelopeAuditV383:
    """Audit all synchronized car pairs using identical circular envelopes."""
    if run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V383 requires a V377-compatible tracked run")
    car_ids = set(run.samples_by_car)
    if len(car_ids) != 18:
        raise ValueError("V383 requires exactly 18 cars")
    if not isfinite(envelope_radius_m) or envelope_radius_m <= 0:
        raise ValueError("V383 shared envelope radius must be finite and positive")
    if not isfinite(run.circuit_length_m) or run.circuit_length_m <= 0:
        raise ValueError("V383 circuit length must be finite and positive")

    ordered_ids = sorted(car_ids)
    reference = run.samples_by_car[ordered_ids[0]]
    if not reference:
        raise ValueError("V383 cannot audit empty motion streams")
    timestamps = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in timestamps):
        raise ValueError("V383 timestamps must be finite")
    if any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V383 timestamps must increase strictly")

    for cid in ordered_ids:
        rows = run.samples_by_car[cid]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V383 requires identical synchronized timestamps")
        if any(not isfinite(row.distance_m) or not isfinite(row.lateral_offset_m)
               for row in rows):
            raise ValueError("V383 centre-point coordinates must be finite")

    pair_count = len(ordered_ids) * (len(ordered_ids) - 1) // 2
    clearance = 2.0 * envelope_radius_m
    overlaps = []
    for index, timestamp in enumerate(timestamps):
        for i, car_a in enumerate(ordered_ids):
            a = run.samples_by_car[car_a][index]
            for car_b in ordered_ids[i + 1:]:
                b = run.samples_by_car[car_b][index]
                raw_longitudinal = abs(a.distance_m - b.distance_m)
                longitudinal = min(raw_longitudinal, run.circuit_length_m - raw_longitudinal)
                lateral = abs(a.lateral_offset_m - b.lateral_offset_m)
                centre_distance = hypot(longitudinal, lateral)
                if centre_distance < clearance:
                    overlaps.append(PointEnvelopeOverlapV383(
                        timestamp, car_a, car_b, centre_distance, clearance
                    ))
    return SimpleEnvelopeAuditV383(len(timestamps), pair_count, envelope_radius_m, tuple(overlaps))


def audit_complete_overtake_v383(
    tracked: ContinuousLateralRunV380,
    overtake: OvertakeTargetRunV381,
    *,
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
) -> IntegratedOvertakeAuditV383:
    """Combine the V382 pass test with a full-timeline simple-envelope audit."""
    if tracked.run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V383 requires the V380 tracked V377 run")
    if overtake.provenance != "EXPLICIT_OVERTAKE_PHASE_TARGETS":
        raise ValueError("V383 requires an explicit V381 overtake plan")
    longitudinal = verify_overtake_longitudinal_outcome_v382(
        tracked.run,
        attacker_id=overtake.attacker_id,
        defender_id=overtake.defender_id,
        phases=overtake.phases,
        initial_attacker_deficit_m=initial_attacker_deficit_m,
        maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
        required_exit_lead_m=required_exit_lead_m,
    )
    envelope = audit_simple_point_envelopes_v383(
        tracked.run, envelope_radius_m=envelope_radius_m
    )
    envelope_clear = not envelope.overlaps
    return IntegratedOvertakeAuditV383(
        longitudinal, envelope, envelope_clear, longitudinal.passed and envelope_clear
    )


__all__ = [
    "PointEnvelopeOverlapV383", "SimpleEnvelopeAuditV383",
    "IntegratedOvertakeAuditV383", "audit_simple_point_envelopes_v383",
    "audit_complete_overtake_v383",
]
