"""V365 — contextual diagnostics for long centerline segments.

The report deliberately does not classify a segment as a certified straight:
two endpoints and adjacent chords cannot reveal curvature hidden between them.
"""
from __future__ import annotations

import math
from typing import Any


def _bearing_deg(a: list[float], b: list[float]) -> float:
    return math.degrees(math.atan2(float(b[1]) - float(a[1]), float(b[0]) - float(a[0])))


def _heading_delta_deg(a: float, b: float) -> float:
    return abs((b - a + 180.0) % 360.0 - 180.0)


def audit_longest_segment_context_v365(track: dict[str, Any]) -> dict[str, Any]:
    points = track.get("points")
    if not isinstance(points, list) or len(points) < 4:
        raise ValueError("at least four points required")
    for point in points:
        if (
            not isinstance(point, (list, tuple))
            or len(point) != 2
            or any(
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                for value in point
            )
        ):
            raise ValueError("invalid or non-finite coordinate")

    segments = []
    for index, (start, end) in enumerate(zip(points, points[1:])):
        length = math.hypot(float(end[0]) - float(start[0]), float(end[1]) - float(start[1]))
        if length <= 1e-6:
            raise ValueError("zero-length consecutive segment")
        segments.append((length, index))

    length, index = max(segments)
    if index == 0 or index + 2 >= len(points):
        raise ValueError("longest segment has insufficient adjacent context")

    previous_heading = _bearing_deg(points[index - 1], points[index])
    segment_heading = _bearing_deg(points[index], points[index + 1])
    next_heading = _bearing_deg(points[index + 1], points[index + 2])

    return {
        "segment_index": index,
        "segment_length_m": round(length, 2),
        "previous_segment_length_m": round(
            math.hypot(
                float(points[index][0]) - float(points[index - 1][0]),
                float(points[index][1]) - float(points[index - 1][1]),
            ),
            2,
        ),
        "next_segment_length_m": round(
            math.hypot(
                float(points[index + 2][0]) - float(points[index + 1][0]),
                float(points[index + 2][1]) - float(points[index + 1][1]),
            ),
            2,
        ),
        "previous_heading_deg": round(previous_heading, 2),
        "segment_heading_deg": round(segment_heading, 2),
        "next_heading_deg": round(next_heading, 2),
        "entry_heading_delta_deg": round(_heading_delta_deg(previous_heading, segment_heading), 2),
        "exit_heading_delta_deg": round(_heading_delta_deg(segment_heading, next_heading), 2),
        "interpretation": "ENDPOINT_ALIGNMENT_ONLY_NOT_STRAIGHT_CERTIFICATION",
    }
