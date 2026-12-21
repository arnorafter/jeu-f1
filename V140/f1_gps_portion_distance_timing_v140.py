"""V140 — distance-weighted GPS elapsed-time allocation across track portions.

Offline calibration research only. No production lap times or game rules change.
"""
from __future__ import annotations

import math
from typing import Any, Sequence

from V137.f1_gps_portion_alignment_v137 import build_point_to_portion_map_v137


def summarize_gps_portion_timing_by_distance_v140(
    *,
    projection_result: dict[str, Any],
    timestamps: Sequence[Any],
    track_points: Sequence[tuple[float, float]],
    portions: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Allocate each timestamp interval across every crossed portion by distance.

    V139 split a boundary-crossing interval 50/50 between its endpoint
    portions. V140 instead measures the path distance through each portion and
    allocates elapsed time in proportion to that distance. GPS samples are
    assumed to follow the circuit's forward direction; wrap across start/finish
    is supported. This is a measurement method, not a production rule.
    """
    projections = projection_result.get("projections")
    if not isinstance(projections, list) or len(projections) < 2:
        raise ValueError("projection_result must contain at least two projections")
    if len(timestamps) != len(projections):
        raise ValueError("timestamp count must match projection sample count")
    if len(track_points) < 3:
        raise ValueError("track_points must contain at least three points")

    seconds = []
    for value in timestamps:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("timestamps must be numeric seconds")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("timestamps must be finite")
        seconds.append(number)
    if any(b <= a for a, b in zip(seconds, seconds[1:])):
        raise ValueError("timestamps must be strictly increasing")

    point_map = build_point_to_portion_map_v137(len(track_points), portions)
    segment_lengths = []
    for index, point in enumerate(track_points):
        nxt = track_points[(index + 1) % len(track_points)]
        length = math.hypot(float(nxt[0]) - float(point[0]), float(nxt[1]) - float(point[1]))
        if not math.isfinite(length) or length <= 0:
            raise ValueError("track segments must have finite positive lengths")
        segment_lengths.append(length)

    cumulative = [0.0]
    for length in segment_lengths:
        cumulative.append(cumulative[-1] + length)
    track_length = cumulative[-1]

    direction = projection_result.get("track_direction", "forward")
    if direction not in ("forward", "reverse"):
        raise ValueError("track_direction must be forward or reverse")
    if direction == "forward":
        travel_lengths = segment_lengths
        travel_cumulative = cumulative
        travel_portions = [point_map[index] for index in range(len(track_points))]
    else:
        # Reverse traversal starts at original point 0, then follows n-1, n-2, ...
        travel_lengths = [
            segment_lengths[(len(track_points) - 1 - index) % len(track_points)]
            for index in range(len(track_points))
        ]
        travel_cumulative = [0.0]
        for length in travel_lengths:
            travel_cumulative.append(travel_cumulative[-1] + length)
        travel_portions = [
            point_map[(len(track_points) - 1 - index) % len(track_points)]
            for index in range(len(track_points))
        ]

    positions = []
    for projection in projections:
        segment = projection.get("segment_index")
        fraction = projection.get("segment_fraction")
        if isinstance(segment, bool) or not isinstance(segment, int) or not 0 <= segment < len(track_points):
            raise ValueError("projection segment_index is outside the track")
        if isinstance(fraction, bool) or not isinstance(fraction, (int, float)):
            raise ValueError("projection segment_fraction must be numeric")
        fraction = float(fraction)
        if not math.isfinite(fraction) or not 0.0 <= fraction <= 1.0:
            raise ValueError("projection segment_fraction must be between zero and one")
        if direction == "forward":
            positions.append(travel_cumulative[segment] + fraction * travel_lengths[segment])
        else:
            reverse_segment = (len(track_points) - 1 - segment) % len(track_points)
            reverse_fraction = 1.0 - fraction
            positions.append(
                travel_cumulative[reverse_segment] + reverse_fraction * travel_lengths[reverse_segment]
            )

    totals: dict[int, dict[str, float | int]] = {}
    interval_count = 0
    for index, (start, end) in enumerate(zip(positions, positions[1:])):
        if end < start:
            end += track_length
        distance = end - start
        if distance > track_length + 1e-8:
            raise ValueError("consecutive GPS samples cannot span more than one full lap")
        duration = seconds[index + 1] - seconds[index]
        if distance <= 1e-10:
            portion = projections[index]["portion_index"]
            totals.setdefault(portion, {"sample_count": 0, "distance_m": 0.0, "elapsed_s": 0.0})
            totals[portion]["sample_count"] += 1
            totals[portion]["elapsed_s"] += duration
            interval_count += 1
            continue

        cursor = start
        interval_distances: dict[int, float] = {}
        while cursor < end - 1e-10:
            lap_cursor = cursor % track_length
            segment = 0
            lo, hi = 0, len(segment_lengths)
            while lo < hi:
                mid = (lo + hi) // 2
                if travel_cumulative[mid + 1] <= lap_cursor + 1e-10:
                    lo = mid + 1
                else:
                    hi = mid
            segment = min(lo, len(travel_lengths) - 1)
            boundary = cursor + (travel_cumulative[segment + 1] - lap_cursor)
            step_end = min(end, boundary)
            step = step_end - cursor
            portion = travel_portions[segment]
            interval_distances[portion] = interval_distances.get(portion, 0.0) + step
            cursor = step_end

        for portion, portion_distance in interval_distances.items():
            entry = totals.setdefault(portion, {"sample_count": 0, "distance_m": 0.0, "elapsed_s": 0.0})
            entry["sample_count"] += 1
            entry["distance_m"] += portion_distance
            entry["elapsed_s"] += duration * portion_distance / distance
        interval_count += 1

    total_elapsed = seconds[-1] - seconds[0]
    allocated = sum(float(item["elapsed_s"]) for item in totals.values())
    if not math.isclose(allocated, total_elapsed, rel_tol=1e-10, abs_tol=1e-9):
        raise ArithmeticError("distance-weighted allocation did not conserve elapsed time")

    return {
        "sample_count": len(projections),
        "interval_count": interval_count,
        "track_length_m": track_length,
        "elapsed_s": total_elapsed,
        "portions": [
            {"portion_index": key, **totals[key]}
            for key in sorted(totals)
        ],
        "allocation_conserves_elapsed_time": True,
        "allocation_method": "elapsed_time_proportional_to_track_distance_within_each_portion",
        "scope": "offline_calibration_research_only",
        "production_chronos_modified": False,
    }


__all__ = ["summarize_gps_portion_timing_by_distance_v140"]
