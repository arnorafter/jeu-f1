"""V448 — strict acceptance of source-derived left/right circuit edges.

This module does not digitize or invent track edges. It validates metric edge
coordinates already obtained from an identified survey/CAD/GIS source and
converts them into V393's station-local width profile.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from typing import Sequence

from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393,
)


@dataclass(frozen=True)
class TrackEdgePointV448:
    distance_m: float
    x_m: float
    y_m: float


@dataclass(frozen=True)
class TrackEdgeSourceV448:
    issuing_body: str
    source_file: str
    revision_date: str
    layout_name: str
    coordinate_reference_system: str
    units: str
    boundary_definition: str
    licence: str
    sha256: str


@dataclass(frozen=True)
class AcceptedTrackEdgesV448:
    geometry: TrackGeometryV393
    source: TrackEdgeSourceV448
    minimum_width_left_m: float
    minimum_width_right_m: float
    maximum_width_left_m: float
    maximum_width_right_m: float
    sample_count: int
    production_ready: bool = True
    provenance: str = "SOURCE_DERIVED_METRIC_LEFT_RIGHT_TRACK_EDGE_POLYLINES"


def _unit(dx: float, dy: float) -> tuple[float, float]:
    length = hypot(dx, dy)
    if not isfinite(length) or length <= 1e-8:
        raise ValueError("V448 centreline tangent is degenerate")
    return dx / length, dy / length


def _tangent(points: Sequence[TrackCentrelinePointV393], index: int) -> tuple[float, float]:
    before = points[max(0, index - 1)]
    after = points[min(len(points) - 1, index + 1)]
    return _unit(after.x_m - before.x_m, after.y_m - before.y_m)


def validate_track_edges_v448(
    centreline: TrackGeometryV393,
    left_edge: Sequence[TrackEdgePointV448],
    right_edge: Sequence[TrackEdgePointV448],
    source: TrackEdgeSourceV448,
    *,
    target_max_station_gap_m: float = 1.0,
    minimum_width_m: float = 4.0,
    maximum_width_m: float = 30.0,
) -> AcceptedTrackEdgesV448:
    """Validate paired metric edge polylines and derive signed local widths.

    Each edge point must correspond to the same centreline station. The left
    edge must lie left of travel and the right edge right of travel. This
    strict station-matched input avoids silently projecting an unrelated map.
    """
    required = (
        source.issuing_body, source.source_file, source.revision_date,
        source.layout_name, source.coordinate_reference_system,
        source.boundary_definition, source.licence, source.sha256,
    )
    if any(not isinstance(value, str) or not value.strip() for value in required):
        raise ValueError("V448 source provenance fields must all be populated")
    if source.units != "m":
        raise ValueError("V448 edge coordinates must use metres")
    if len(source.sha256) != 64 or any(c not in "0123456789abcdefABCDEF" for c in source.sha256):
        raise ValueError("V448 source SHA-256 must contain exactly 64 hexadecimal characters")
    if len(centreline.points) < 3 or len(left_edge) != len(centreline.points) or len(right_edge) != len(centreline.points):
        raise ValueError("V448 requires paired left/right edge samples at every centreline station")
    if not (0 < target_max_station_gap_m <= 1.0):
        raise ValueError("V448 target station gap must be positive and no greater than 1 metre")
    if not (0 < minimum_width_m < maximum_width_m):
        raise ValueError("V448 width bounds are invalid")

    left_widths: list[float] = []
    right_widths: list[float] = []
    for i, centre in enumerate(centreline.points):
        left, right = left_edge[i], right_edge[i]
        values = (left.distance_m, left.x_m, left.y_m,
                  right.distance_m, right.x_m, right.y_m)
        if not all(isfinite(v) for v in values):
            raise ValueError("V448 edge coordinates and stations must be finite")
        if abs(left.distance_m - centre.distance_m) > 1e-4 or abs(right.distance_m - centre.distance_m) > 1e-4:
            raise ValueError("V448 left/right edge stations must match the centreline")
        if i and centre.distance_m - centreline.points[i - 1].distance_m > target_max_station_gap_m + 1e-6:
            raise ValueError("V448 centreline/edge sampling exceeds the 1 metre acceptance interval")
        tx, ty = _tangent(centreline.points, i)
        # Right of travel is (ty, -tx); left is its negative.
        left_offset = (left.x_m - centre.x_m) * -ty + (left.y_m - centre.y_m) * tx
        right_offset = (right.x_m - centre.x_m) * ty - (right.y_m - centre.y_m) * tx
        if left_offset <= 0 or right_offset <= 0:
            raise ValueError("V448 edge order/orientation invalid: left and right edges must straddle centreline")
        if not (minimum_width_m <= left_offset <= maximum_width_m and minimum_width_m <= right_offset <= maximum_width_m):
            raise ValueError("V448 station-local track width is outside configured plausibility bounds")
        left_widths.append(left_offset)
        right_widths.append(right_offset)

    points = tuple(
        TrackCentrelinePointV393(
            p.distance_m, p.x_m, p.y_m, right_widths[i], left_widths[i]
        )
        for i, p in enumerate(centreline.points)
    )
    return AcceptedTrackEdgesV448(
        TrackGeometryV393(centreline.circuit_length_m, points), source,
        min(left_widths), min(right_widths), max(left_widths),
        max(right_widths), len(points),
    )


__all__ = [
    "TrackEdgePointV448", "TrackEdgeSourceV448", "AcceptedTrackEdgesV448",
    "validate_track_edges_v448",
]
