"""V378 — explicit Frenet-envelope overlap audit for synchronized lateral runs.

This is a geometric screening test in longitudinal/lateral coordinates, not a
contact solver. Vehicle length and width are mandatory per-car inputs. The
model treats each vehicle as a rectangle in local track coordinates and does
not infer dimensions, yaw, suspension, or track limits.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377


@dataclass(frozen=True)
class EnvelopeOverlapV378:
    timestamp_s: float
    car_a: str
    car_b: str
    longitudinal_gap_m: float
    lateral_gap_m: float
    required_longitudinal_clearance_m: float
    required_lateral_clearance_m: float


@dataclass(frozen=True)
class EnvelopeAuditV378:
    checked_timestamps: int
    checked_pairs_per_timestamp: int
    overlaps: tuple[EnvelopeOverlapV378, ...]
    provenance: str = "EXPLICIT_FRENET_RECTANGLE_SCREEN"


def audit_vehicle_envelope_overlaps_v378(
    run: LateralMotionRunV377,
    *,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
) -> EnvelopeAuditV378:
    """Find simultaneous pairwise overlaps using caller-supplied dimensions."""
    if run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V378 requires the explicit V377 lateral-motion provenance")
    car_ids = set(run.samples_by_car)
    if len(car_ids) != 18:
        raise ValueError("V378 requires exactly 18 cars")
    if set(vehicle_length_m_by_car) != car_ids or set(vehicle_width_m_by_car) != car_ids:
        raise ValueError("V378 requires explicit length and width for every car")
    for cid in car_ids:
        length = vehicle_length_m_by_car[cid]
        width = vehicle_width_m_by_car[cid]
        if not isfinite(length) or not isfinite(width) or length <= 0 or width <= 0:
            raise ValueError("V378 vehicle dimensions must be finite and positive")

    ordered_ids = sorted(car_ids)
    reference = run.samples_by_car[ordered_ids[0]]
    if not reference:
        raise ValueError("V378 cannot audit an empty motion stream")
    timestamps = tuple(row.timestamp_s for row in reference)
    for cid in ordered_ids:
        rows = run.samples_by_car[cid]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V378 requires identical synchronized timestamps")
        if any(not isfinite(row.distance_m) or not isfinite(row.lateral_offset_m)
               for row in rows):
            raise ValueError("V378 positions must be finite")

    pair_count = len(ordered_ids) * (len(ordered_ids) - 1) // 2
    overlaps = []
    for index, timestamp in enumerate(timestamps):
        for i, car_a in enumerate(ordered_ids):
            a = run.samples_by_car[car_a][index]
            for car_b in ordered_ids[i + 1:]:
                b = run.samples_by_car[car_b][index]
                raw_gap = abs(a.distance_m - b.distance_m)
                longitudinal_gap = min(raw_gap, run.circuit_length_m - raw_gap)
                lateral_gap = abs(a.lateral_offset_m - b.lateral_offset_m)
                longitudinal_clearance = (
                    vehicle_length_m_by_car[car_a] + vehicle_length_m_by_car[car_b]
                ) / 2.0
                lateral_clearance = (
                    vehicle_width_m_by_car[car_a] + vehicle_width_m_by_car[car_b]
                ) / 2.0
                if (longitudinal_gap < longitudinal_clearance
                        and lateral_gap < lateral_clearance):
                    overlaps.append(EnvelopeOverlapV378(
                        timestamp, car_a, car_b, longitudinal_gap, lateral_gap,
                        longitudinal_clearance, lateral_clearance,
                    ))
    return EnvelopeAuditV378(len(timestamps), pair_count, tuple(overlaps))


__all__ = [
    "EnvelopeOverlapV378", "EnvelopeAuditV378",
    "audit_vehicle_envelope_overlaps_v378",
]
