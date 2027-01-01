"""V390 — midpoint temporal screening for two-car oriented envelopes.

V387 checks supplied timestamps. V390 inserts linear midpoint samples between
each pair of synchronized observations, then delegates the oriented SAT check
to the fail-closed V389 entry point. This catches some between-sample crossings
without claiming continuous collision certification or adding physical inputs.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V389.observable_heading_guard_v389 import audit_observable_oriented_duel_v389
from V387.oriented_duel_envelopes_v387 import OrientedDuelAuditV387


@dataclass(frozen=True)
class MidpointDuelAuditV390:
    source_timestamp_count: int
    screened_timestamp_count: int
    audit: OrientedDuelAuditV387
    interpolation: str = "LINEAR_MIDPOINT_SCREEN_ONLY"
    provenance: str = "V390_V389_V387"


def audit_midpoint_swept_duel_v390(
    run: LateralMotionRunV377,
    *,
    attacker_id: str,
    defender_id: str,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
) -> MidpointDuelAuditV390:
    """Insert one linear midpoint per interval for every car, then run V389."""
    if len(run.samples_by_car) != 18:
        raise ValueError("V390 requires the complete 18-car run")
    if attacker_id == defender_id or attacker_id not in run.samples_by_car or defender_id not in run.samples_by_car:
        raise ValueError("V390 requires two distinct cars present in the run")
    reference = run.samples_by_car[attacker_id]
    if len(reference) < 2:
        raise ValueError("V390 requires at least two source timestamps")
    times = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in times) or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("V390 source timestamps must be finite and strictly increasing")

    augmented = {}
    for car_id, rows in run.samples_by_car.items():
        if tuple(row.timestamp_s for row in rows) != times:
            raise ValueError("V390 requires identical synchronized timestamps")
        output = []
        for index, row in enumerate(rows):
            if not all(isfinite(v) for v in (row.distance_m, row.lateral_offset_m)):
                raise ValueError("V390 positions must be finite")
            output.append(row)
            if index + 1 < len(rows):
                nxt = rows[index + 1]
                if not all(isfinite(v) for v in (nxt.distance_m, nxt.lateral_offset_m)):
                    raise ValueError("V390 positions must be finite")
                output.append(LateralMotionSampleV377(
                    (row.timestamp_s + nxt.timestamp_s) / 2.0,
                    (row.distance_m + nxt.distance_m) / 2.0,
                    (row.speed_kmh + nxt.speed_kmh) / 2.0,
                    (row.lateral_offset_m + nxt.lateral_offset_m) / 2.0,
                ))
        augmented[car_id] = tuple(output)

    dense_run = LateralMotionRunV377(run.circuit_length_m, augmented)
    audit = audit_observable_oriented_duel_v389(
        dense_run,
        attacker_id=attacker_id,
        defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
    )
    return MidpointDuelAuditV390(len(times), len(times) * 2 - 1, audit)


__all__ = ["MidpointDuelAuditV390", "audit_midpoint_swept_duel_v390"]
