"""V392 — conservative interval clearance bound for a two-car duel.

A circumscribed circle around each oriented vehicle contains it at every yaw.
For linearly interpolated centre motion, a relative centre segment whose minimum
distance from the origin exceeds the sum of the two circumradii is certified
clear for that interval. Other intervals are unresolved, never labelled as a
collision. This is a conservative broad phase, not a continuous collision solver.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import hypot, sqrt, isfinite
from typing import Mapping
from V377.lateral_motion_v377 import LateralMotionRunV377
from V391.adaptive_duel_sweep_v391 import AdaptiveDuelAuditV391, audit_adaptive_duel_v391

@dataclass(frozen=True)
class SweptIntervalV392:
    interval_index: int
    minimum_relative_centre_distance_m: float
    conservative_radius_sum_m: float
    certified_clear: bool

@dataclass(frozen=True)
class ConservativeDuelAuditV392:
    sampled_audit: AdaptiveDuelAuditV391
    intervals: tuple[SweptIntervalV392, ...]
    certified_clear_interval_count: int
    unresolved_interval_count: int
    method: str = "CIRCUMSCRIBED_CIRCLE_RELATIVE_SEGMENT_BOUND"
    provenance: str = "V392_V391"

def _segment_distance_to_origin_v392(x0: float,y0: float,x1: float,y1: float)->float:
    dx,dy=x1-x0,y1-y0
    denom=dx*dx+dy*dy
    t=0.0 if denom==0 else max(0.0,min(1.0,-(x0*dx+y0*dy)/denom))
    return hypot(x0+t*dx,y0+t*dy)

def audit_conservative_duel_v392(
    run: LateralMotionRunV377, *, attacker_id: str, defender_id: str,
    vehicle_length_m_by_car: Mapping[str,float],
    vehicle_width_m_by_car: Mapping[str,float],
)->ConservativeDuelAuditV392:
    sampled=audit_adaptive_duel_v391(
        run,attacker_id=attacker_id,defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car)
    a=run.samples_by_car[attacker_id]; b=run.samples_by_car[defender_id]
    ra=0.5*hypot(vehicle_length_m_by_car[attacker_id],vehicle_width_m_by_car[attacker_id])
    rb=0.5*hypot(vehicle_length_m_by_car[defender_id],vehicle_width_m_by_car[defender_id])
    radius=ra+rb
    rows=[]
    for i in range(len(a)-1):
        x0=(b[i].distance_m-a[i].distance_m+run.circuit_length_m/2)%run.circuit_length_m-run.circuit_length_m/2
        y0=b[i].lateral_offset_m-a[i].lateral_offset_m
        x1=(b[i+1].distance_m-a[i+1].distance_m+run.circuit_length_m/2)%run.circuit_length_m-run.circuit_length_m/2
        y1=b[i+1].lateral_offset_m-a[i+1].lateral_offset_m
        d=_segment_distance_to_origin_v392(x0,y0,x1,y1)
        rows.append(SweptIntervalV392(i,d,radius,d>radius))
    clear=sum(r.certified_clear for r in rows)
    return ConservativeDuelAuditV392(sampled,tuple(rows),clear,len(rows)-clear)

__all__=["SweptIntervalV392","ConservativeDuelAuditV392","audit_conservative_duel_v392"]
