"""V387 — oriented rectangular envelope audit for a two-car duel.

Vehicle dimensions and the pair under examination are explicit inputs.
Heading is estimated from synchronized Frenet centre positions using a
central/one-sided finite difference. Rectangles are checked with the separating
axis theorem. This remains a Frenet-plane screening model: it does not infer
track curvature, yaw from telemetry, body deformation, or track boundaries.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, hypot, isfinite, sin
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377


@dataclass(frozen=True)
class OrientedEnvelopeOverlapV387:
    timestamp_s: float
    attacker_id: str
    defender_id: str
    centre_distance_m: float
    minimum_separation_margin_m: float


@dataclass(frozen=True)
class OrientedDuelAuditV387:
    attacker_id: str
    defender_id: str
    checked_timestamps: int
    overlaps: tuple[OrientedEnvelopeOverlapV387, ...]
    provenance: str = "FRENET_ORIENTED_RECTANGLES_SAT"


def _shortest_delta_v387(delta: float, circuit_length_m: float) -> float:
    return (delta + circuit_length_m / 2.0) % circuit_length_m - circuit_length_m / 2.0


def _heading_v387(rows, index: int, circuit_length_m: float) -> tuple[float, float]:
    if len(rows) == 1:
        return 1.0, 0.0
    lo = max(0, index - 1)
    hi = min(len(rows) - 1, index + 1)
    first, last = rows[lo], rows[hi]
    dx = _shortest_delta_v387(last.distance_m - first.distance_m, circuit_length_m)
    dy = last.lateral_offset_m - first.lateral_offset_m
    magnitude = hypot(dx, dy)
    if not isfinite(magnitude) or magnitude <= 1e-12:
        raise ValueError("V387 cannot infer vehicle heading from a degenerate position interval")
    return dx / magnitude, dy / magnitude


def _axes_v387(heading: tuple[float, float]) -> tuple[tuple[float, float], tuple[float, float]]:
    forward = heading
    return forward, (-forward[1], forward[0])


def _project_radius_v387(
    axis: tuple[float, float], heading: tuple[float, float],
    half_length: float, half_width: float,
) -> float:
    forward, lateral = _axes_v387(heading)
    return (
        half_length * abs(axis[0] * forward[0] + axis[1] * forward[1])
        + half_width * abs(axis[0] * lateral[0] + axis[1] * lateral[1])
    )


def _separation_margin_v387(
    a: tuple[float, float], b: tuple[float, float],
    heading_a: tuple[float, float], heading_b: tuple[float, float],
    length_a: float, width_a: float, length_b: float, width_b: float,
    circuit_length_m: float,
) -> float:
    dx = _shortest_delta_v387(b[0] - a[0], circuit_length_m)
    dy = b[1] - a[1]
    delta = (dx, dy)
    axes = (*_axes_v387(heading_a), *_axes_v387(heading_b))
    margins = []
    for axis in axes:
        centre_projection = abs(delta[0] * axis[0] + delta[1] * axis[1])
        radius_a = _project_radius_v387(axis, heading_a, length_a / 2.0, width_a / 2.0)
        radius_b = _project_radius_v387(axis, heading_b, length_b / 2.0, width_b / 2.0)
        margins.append(centre_projection - radius_a - radius_b)
    return max(margins)


def audit_oriented_duel_envelopes_v387(
    run: LateralMotionRunV377,
    *,
    attacker_id: str,
    defender_id: str,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
) -> OrientedDuelAuditV387:
    """Check only the requested two-car duel using oriented rectangles."""
    if run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V387 requires explicit V377 lateral-motion provenance")
    ids = set(run.samples_by_car)
    if len(ids) != 18:
        raise ValueError("V387 requires the complete 18-car synchronized run")
    if attacker_id == defender_id or attacker_id not in ids or defender_id not in ids:
        raise ValueError("V387 requires two distinct cars present in the run")
    if set(vehicle_length_m_by_car) != ids or set(vehicle_width_m_by_car) != ids:
        raise ValueError("V387 requires dimensions for all 18 cars")
    for cid in ids:
        length, width = vehicle_length_m_by_car[cid], vehicle_width_m_by_car[cid]
        if not isfinite(length) or not isfinite(width) or length <= 0 or width <= 0:
            raise ValueError("V387 dimensions must be finite and positive")
    if not isfinite(run.circuit_length_m) or run.circuit_length_m <= 0:
        raise ValueError("V387 circuit length must be finite and positive")

    reference = run.samples_by_car[attacker_id]
    if not reference:
        raise ValueError("V387 cannot audit empty streams")
    timestamps = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in timestamps):
        raise ValueError("V387 timestamps must be finite")
    for cid in ids:
        rows = run.samples_by_car[cid]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V387 requires identical synchronized timestamps")
        if any(not isfinite(v) for row in rows
               for v in (row.distance_m, row.lateral_offset_m)):
            raise ValueError("V387 positions must be finite")
    if any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V387 timestamps must increase strictly")

    attacker_rows = run.samples_by_car[attacker_id]
    defender_rows = run.samples_by_car[defender_id]
    overlaps = []
    for index, timestamp in enumerate(timestamps):
        a, b = attacker_rows[index], defender_rows[index]
        heading_a = _heading_v387(attacker_rows, index, run.circuit_length_m)
        heading_b = _heading_v387(defender_rows, index, run.circuit_length_m)
        dx = _shortest_delta_v387(b.distance_m - a.distance_m, run.circuit_length_m)
        centre_distance = hypot(dx, b.lateral_offset_m - a.lateral_offset_m)
        margin = _separation_margin_v387(
            (a.distance_m, a.lateral_offset_m),
            (b.distance_m, b.lateral_offset_m),
            heading_a, heading_b,
            vehicle_length_m_by_car[attacker_id], vehicle_width_m_by_car[attacker_id],
            vehicle_length_m_by_car[defender_id], vehicle_width_m_by_car[defender_id],
            run.circuit_length_m,
        )
        if margin < 0:
            overlaps.append(OrientedEnvelopeOverlapV387(
                timestamp, attacker_id, defender_id, centre_distance, margin
            ))
    return OrientedDuelAuditV387(attacker_id, defender_id, len(timestamps), tuple(overlaps))


__all__ = ["OrientedEnvelopeOverlapV387", "OrientedDuelAuditV387",
           "audit_oriented_duel_envelopes_v387"]
