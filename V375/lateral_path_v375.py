"""V375 — deterministic XY position from distance and signed lateral controls.

Positive lateral offset is right of the supplied point order; negative is left.
The profile is input data, not an AI decision or an invented racing line.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Iterable

from track_geometry_v375 import TrackGeometryV375


@dataclass(frozen=True)
class LateralControlPointV375:
    distance_m: float
    lateral_offset_m: float


@dataclass(frozen=True)
class TrackPositionV375:
    circuit_distance_m: float
    lateral_offset_m: float
    x_m: float
    y_m: float
    segment_index: int


@dataclass(frozen=True)
class LateralPathProfileV375:
    """Piecewise-linear, lap-wrapping lateral controls supplied by the runtime."""
    controls: tuple[LateralControlPointV375, ...]
    circuit_length_m: float

    @classmethod
    def from_controls(cls, controls: Iterable[LateralControlPointV375],
                      circuit_length_m: float) -> "LateralPathProfileV375":
        if not isfinite(circuit_length_m) or circuit_length_m <= 0:
            raise ValueError("V375 profile requires a positive finite circuit length")
        items = tuple(controls)
        if not items:
            raise ValueError("V375 lateral profile requires at least one control point")
        if any(not isfinite(p.distance_m) or not isfinite(p.lateral_offset_m)
               for p in items):
            raise ValueError("V375 lateral controls must be finite")
        if any(p.distance_m < 0 or p.distance_m >= circuit_length_m for p in items):
            raise ValueError("V375 control distances must lie within one lap")
        if tuple(sorted(p.distance_m for p in items)) != tuple(p.distance_m for p in items):
            raise ValueError("V375 control points must be sorted by circuit distance")
        if len({p.distance_m for p in items}) != len(items):
            raise ValueError("V375 control distances must be unique")
        return cls(items, float(circuit_length_m))

    def offset_at(self, distance_m: float) -> float:
        if not isfinite(distance_m):
            raise ValueError("V375 query distance must be finite")
        d = distance_m % self.circuit_length_m
        if len(self.controls) == 1:
            return self.controls[0].lateral_offset_m
        # Find the bracketing pair, including the wrap across the start line.
        for i, left in enumerate(self.controls):
            right = self.controls[(i + 1) % len(self.controls)]
            start = left.distance_m
            end = right.distance_m if i + 1 < len(self.controls) else right.distance_m + self.circuit_length_m
            query = d if d >= start else d + self.circuit_length_m
            if start <= query <= end:
                ratio = (query - start) / (end - start)
                return left.lateral_offset_m + ratio * (
                    right.lateral_offset_m - left.lateral_offset_m)
        raise RuntimeError("V375 could not interpolate lateral controls")


def position_from_distance_offset_v375(
    geometry: TrackGeometryV375, distance_m: float, lateral_offset_m: float
) -> TrackPositionV375:
    """Return XY at a centreline distance plus a signed right-positive offset."""
    if not isfinite(distance_m) or not isfinite(lateral_offset_m):
        raise ValueError("V375 position inputs must be finite")
    distance = distance_m % geometry.circuit_length_m
    (cx, cy), (tx, ty) = geometry._point_and_tangent(distance)
    # Right-hand normal for the tangent (tx, ty).
    x = cx + lateral_offset_m * ty
    y = cy - lateral_offset_m * tx
    projection = geometry.project_xy(x, y)
    return TrackPositionV375(
        circuit_distance_m=distance,
        lateral_offset_m=lateral_offset_m,
        x_m=x,
        y_m=y,
        segment_index=projection.segment_index,
    )


def position_from_profile_v375(
    geometry: TrackGeometryV375, profile: LateralPathProfileV375, distance_m: float
) -> TrackPositionV375:
    if abs(profile.circuit_length_m - geometry.circuit_length_m) > 1e-5:
        raise ValueError("V375 lateral profile and geometry lengths do not match")
    return position_from_distance_offset_v375(
        geometry, distance_m, profile.offset_at(distance_m)
    )


def width_status_v375(track_widths_lr_m, position: TrackPositionV375) -> str:
    """Return UNKNOWN without a source width profile; never invent track limits."""
    if track_widths_lr_m is None:
        return "UNKNOWN_NO_SOURCE_WIDTHS"
    if position.segment_index >= len(track_widths_lr_m):
        raise ValueError("V375 width profile does not align with geometry")
    left, right = track_widths_lr_m[position.segment_index]
    if position.lateral_offset_m < -left or position.lateral_offset_m > right:
        return "OUTSIDE_SOURCE_WIDTH_PROFILE"
    return "WITHIN_SOURCE_WIDTH_PROFILE"


__all__ = [
    "LateralControlPointV375", "TrackPositionV375", "LateralPathProfileV375",
    "position_from_distance_offset_v375", "position_from_profile_v375",
    "width_status_v375",
]
