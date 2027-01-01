"""V391 — geometry-scaled adaptive temporal screening for a two-car duel.

The subdivision count is derived from the explicit vehicle widths and relative
centre displacement. It is an algorithmic screening resolution, not a physical
contact law or continuous-time certificate. V390 and earlier remain unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import ceil, hypot, isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V389.observable_heading_guard_v389 import audit_observable_oriented_duel_v389
from V387.oriented_duel_envelopes_v387 import OrientedDuelAuditV387


@dataclass(frozen=True)
class AdaptiveDuelAuditV391:
    source_timestamp_count: int
    screened_timestamp_count: int
    subdivisions_by_interval: tuple[int, ...]
    maximum_relative_step_m: float
    audit: OrientedDuelAuditV387
    resolution_rule: str = "MAX_RELATIVE_CENTRE_STEP_HALF_MINIMUM_EXPLICIT_WIDTH"
    provenance: str = "V391_V389_V387"


def _delta_s391(delta: float, length: float) -> float:
    return (delta + length / 2.0) % length - length / 2.0


def audit_adaptive_duel_v391(
    run: LateralMotionRunV377, *, attacker_id: str, defender_id: str,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
) -> AdaptiveDuelAuditV391:
    if len(run.samples_by_car) != 18:
        raise ValueError("V391 requires the complete 18-car run")
    ids = set(run.samples_by_car)
    if attacker_id == defender_id or attacker_id not in ids or defender_id not in ids:
        raise ValueError("V391 requires two distinct cars present in the run")
    if set(vehicle_width_m_by_car) != ids or set(vehicle_length_m_by_car) != ids:
        raise ValueError("V391 requires dimensions for all 18 cars")
    widths = [vehicle_width_m_by_car[attacker_id], vehicle_width_m_by_car[defender_id]]
    if any(not isfinite(v) or v <= 0 for v in widths):
        raise ValueError("V391 duel widths must be finite and positive")
    if not isfinite(run.circuit_length_m) or run.circuit_length_m <= 0:
        raise ValueError("V391 circuit length must be finite and positive")
    reference = run.samples_by_car[attacker_id]
    if len(reference) < 2:
        raise ValueError("V391 requires at least two source timestamps")
    times = tuple(r.timestamp_s for r in reference)
    if any(not isfinite(t) for t in times) or any(b <= a for a,b in zip(times,times[1:])):
        raise ValueError("V391 timestamps must be finite and strictly increasing")
    for cid in ids:
        rows = run.samples_by_car[cid]
        if tuple(r.timestamp_s for r in rows) != times:
            raise ValueError("V391 requires identical synchronized timestamps")
        for r in rows:
            if not all(isfinite(v) for v in (r.distance_m,r.lateral_offset_m,r.speed_kmh)):
                raise ValueError("V391 samples must be finite")
    step_limit = min(widths) / 2.0
    subdivisions=[]
    max_step=0.0
    for i in range(len(times)-1):
        a0,a1=run.samples_by_car[attacker_id][i:i+2]
        d0,d1=run.samples_by_car[defender_id][i:i+2]
        rel0=(_delta_s391(d0.distance_m-a0.distance_m,run.circuit_length_m),
              d0.lateral_offset_m-a0.lateral_offset_m)
        rel1=(_delta_s391(d1.distance_m-a1.distance_m,run.circuit_length_m),
              d1.lateral_offset_m-a1.lateral_offset_m)
        displacement=hypot(rel1[0]-rel0[0],rel1[1]-rel0[1])
        count=max(2,ceil(displacement/step_limit))
        subdivisions.append(count)
        max_step=max(max_step,displacement/count)
    augmented={cid:[] for cid in ids}
    for i in range(len(times)-1):
        count=subdivisions[i]
        for j in range(count):
            ratio=j/count
            for cid in ids:
                a,b=run.samples_by_car[cid][i:i+2]
                augmented[cid].append(LateralMotionSampleV377(
                    a.timestamp_s+(b.timestamp_s-a.timestamp_s)*ratio,
                    a.distance_m+(b.distance_m-a.distance_m)*ratio,
                    a.speed_kmh+(b.speed_kmh-a.speed_kmh)*ratio,
                    a.lateral_offset_m+(b.lateral_offset_m-a.lateral_offset_m)*ratio,
                ))
    for cid in ids:
        augmented[cid].append(run.samples_by_car[cid][-1])
    dense=LateralMotionRunV377(run.circuit_length_m,{k:tuple(v) for k,v in augmented.items()})
    audit=audit_observable_oriented_duel_v389(
        dense,attacker_id=attacker_id,defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
    )
    return AdaptiveDuelAuditV391(len(times),len(next(iter(augmented.values()))),
                                 tuple(subdivisions),max_step,audit)


__all__=["AdaptiveDuelAuditV391","audit_adaptive_duel_v391"]
