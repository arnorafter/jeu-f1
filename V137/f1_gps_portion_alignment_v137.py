"""V137 — reusable offline GPS-to-portion alignment and timing tools.

This module is for calibration research only. It does not modify production
chronos, coefficients, or game rules.
"""
from __future__ import annotations

import math
from typing import Any, Iterable, Sequence

Point = tuple[float, float]


def _path_lengths(points: Sequence[Point]) -> tuple[list[float], float]:
    if len(points) < 3:
        raise ValueError("A closed path requires at least three points")
    cumulative = [0.0]
    for i, point in enumerate(points):
        nxt = points[(i + 1) % len(points)]
        cumulative.append(cumulative[-1] + math.hypot(nxt[0] - point[0], nxt[1] - point[1]))
    total = cumulative[-1]
    if total <= 0:
        raise ValueError("Path length must be positive")
    return cumulative, total


def _point_at_distance(points: Sequence[Point], cumulative: Sequence[float], distance: float) -> Point:
    total = cumulative[-1]
    target = distance % total
    lo, hi = 0, len(points)
    while lo < hi:
        mid = (lo + hi) // 2
        if cumulative[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    idx = max(0, min(len(points) - 1, lo - 1))
    start_d = cumulative[idx]
    end_d = cumulative[idx + 1]
    fraction = 0.0 if end_d <= start_d else (target - start_d) / (end_d - start_d)
    a = points[idx]
    b = points[(idx + 1) % len(points)]
    return (a[0] + fraction * (b[0] - a[0]), a[1] + fraction * (b[1] - a[1]))


def _resample_closed_path(points: Sequence[Point], sample_count: int) -> list[Point]:
    if sample_count < 8:
        raise ValueError("At least eight alignment samples are required")
    cumulative, total = _path_lengths(points)
    return [
        _point_at_distance(points, cumulative, total * i / sample_count)
        for i in range(sample_count)
    ]


def _fit_similarity(source: Sequence[Point], target: Sequence[Point], mirror: bool) -> dict[str, float]:
    n = len(source)
    transformed_source = [(x, -y if mirror else y) for x, y in source]
    sx = sum(p[0] for p in transformed_source) / n
    sy = sum(p[1] for p in transformed_source) / n
    tx = sum(p[0] for p in target) / n
    ty = sum(p[1] for p in target) / n
    a = b = denominator = 0.0
    for (x0, y0), (u0, v0) in zip(transformed_source, target):
        x, y = x0 - sx, y0 - sy
        u, v = u0 - tx, v0 - ty
        a += x * u + y * v
        b += x * v - y * u
        denominator += x * x + y * y
    if denominator <= 0:
        raise ValueError("GPS path has no geometric variance")
    theta = math.atan2(b, a)
    scale = math.hypot(a, b) / denominator
    cosine, sine = math.cos(theta), math.sin(theta)
    translation_x = tx - scale * (cosine * sx - sine * sy)
    translation_y = ty - scale * (sine * sx + cosine * sy)
    squared_error = 0.0
    for x0, y0 in transformed_source:
        x = scale * (cosine * x0 - sine * y0) + translation_x
        y = scale * (sine * x0 + cosine * y0) + translation_y
        nearest = min(
            ((x - u) ** 2 + (y - v) ** 2 for u, v in target),
            default=0.0,
        )
        # The nearest-point score is used only as a conservative tie-breaker;
        # the primary residual is the corresponding-point Procrustes residual.
        squared_error += nearest
    corresponding_error = 0.0
    for (x0, y0), (u, v) in zip(transformed_source, target):
        x = scale * (cosine * x0 - sine * y0) + translation_x
        y = scale * (sine * x0 + cosine * y0) + translation_y
        corresponding_error += (x - u) ** 2 + (y - v) ** 2
    return {
        "rmse_m": math.sqrt(corresponding_error / n),
        "nearest_rmse_m": math.sqrt(squared_error / n),
        "scale": scale,
        "rotation_rad": theta,
        "translation_x_m": translation_x,
        "translation_y_m": translation_y,
    }


def align_gps_to_track_v137(
    track_points: Sequence[Point],
    gps_points: Sequence[Point],
    *,
    sample_count: int = 100,
) -> dict[str, Any]:
    """Find the best circular start offset, direction, mirror and 2D similarity fit."""
    if len(track_points) < 8 or len(gps_points) < 8:
        raise ValueError("Track and GPS paths must each contain at least eight points")
    track_cumulative, track_length = _path_lengths(track_points)
    gps_samples = _resample_closed_path(gps_points, sample_count)
    _, gps_length = _path_lengths(gps_points)
    best: dict[str, Any] | None = None
    fractions = [i / sample_count for i in range(sample_count)]
    for offset_index in range(len(track_points)):
        offset_distance = track_cumulative[offset_index]
        for direction in (1, -1):
            target = [
                _point_at_distance(track_points, track_cumulative,
                                   offset_distance + direction * fraction * track_length)
                for fraction in fractions
            ]
            for mirror in (False, True):
                fit = _fit_similarity(gps_samples, target, mirror)
                candidate = {
                    **fit,
                    "offset_index": offset_index,
                    "offset_distance_m": offset_distance,
                    "direction": "forward" if direction == 1 else "reverse",
                    "mirrored": mirror,
                    "track_point_count": len(track_points),
                    "track_length_m": track_length,
                    "gps_path_length_m": gps_length,
                    "sample_count": sample_count,
                }
                if best is None or candidate["rmse_m"] < best["rmse_m"]:
                    best = candidate
    if best is None:
        raise ValueError("No valid GPS-to-track alignment found")
    return best


def build_point_to_portion_map_v137(
    point_count: int,
    portions: Sequence[dict[str, Any]],
) -> tuple[int, ...]:
    """Map each source point to exactly one inclusive, circular portion."""
    if point_count < 1 or not portions:
        raise ValueError("Point count and portions must be non-empty")
    mapping = [-1] * point_count
    for portion_index, portion in enumerate(portions):
        start = int(portion.get("start", portion.get("point_start", -1)))
        end = int(portion.get("end", portion.get("point_end", -1)))
        if not (0 <= start < point_count and 0 <= end < point_count):
            raise ValueError("Portion start/end index is outside the track point range")
        index = start
        while True:
            if mapping[index] != -1:
                raise ValueError(f"Overlapping portions at source point {index}")
            mapping[index] = portion_index
            if index == end:
                break
            index = (index + 1) % point_count
        if sum(1 for _ in ()) != 0:
            raise AssertionError("unreachable")
    if any(index < 0 for index in mapping):
        raise ValueError("Portion mapping leaves one or more source points unassigned")
    return tuple(mapping)


def _interpolate_series(times: Sequence[float], values: Sequence[float], target: float) -> float:
    if len(times) != len(values) or len(times) < 2:
        raise ValueError("Interpolation requires matching time/value arrays")
    if target < times[0] or target > times[-1]:
        raise ValueError("Car-data speed samples do not cover the location timestamps")
    lo, hi = 0, len(times) - 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if times[mid] <= target:
            lo = mid
        else:
            hi = mid
    if times[hi] == times[lo]:
        return float(values[lo])
    fraction = (target - times[lo]) / (times[hi] - times[lo])
    return float(values[lo]) + fraction * (float(values[hi]) - float(values[lo]))


def build_category_time_profile_v137(
    *,
    location_timestamps_s: Sequence[float],
    car_timestamps_s: Sequence[float],
    car_speeds_kmh: Sequence[float],
    lap_start_s: float,
    lap_end_s: float,
    point_count: int,
    lap_start_point_index: int,
    portions: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Assign elapsed time to portion categories using integrated car_data speed."""
    if len(location_timestamps_s) < 2:
        raise ValueError("At least two location timestamps are required")
    if lap_end_s <= lap_start_s:
        raise ValueError("Lap end must be after lap start")
    if any(b <= a for a, b in zip(location_timestamps_s, location_timestamps_s[1:])):
        raise ValueError("Location timestamps must be strictly increasing")
    if any(b <= a for a, b in zip(car_timestamps_s, car_timestamps_s[1:])):
        raise ValueError("Car-data timestamps must be strictly increasing")
    if not (0 <= lap_start_point_index < point_count):
        raise ValueError("Lap start point index is outside the track")
    point_map = build_point_to_portion_map_v137(point_count, portions)
    speeds = [
        _interpolate_series(car_timestamps_s, car_speeds_kmh, float(t))
        for t in location_timestamps_s
    ]
    distances = [
        (b - a) * (v0 + v1) / 2.0 / 3.6
        for a, b, v0, v1 in zip(location_timestamps_s, location_timestamps_s[1:], speeds, speeds[1:])
    ]
    total_distance = sum(distances)
    if total_distance <= 0:
        raise ValueError("Integrated car-data distance must be positive")
    category_times: dict[str, float] = {}
    category_distances: dict[str, float] = {}
    cumulative_distance = 0.0
    for i, (start_t, end_t, distance) in enumerate(zip(
        location_timestamps_s, location_timestamps_s[1:], distances
    )):
        midpoint = cumulative_distance + distance / 2.0
        point_index = (lap_start_point_index + round(midpoint / total_distance * point_count)) % point_count
        portion_index = point_map[point_index]
        category = str(portions[portion_index].get("category", portions[portion_index].get("cat", "unknown")))
        category_times[category] = category_times.get(category, 0.0) + (end_t - start_t)
        cumulative_distance += distance
    start_gap = max(0.0, float(location_timestamps_s[0]) - lap_start_s)
    end_gap = max(0.0, lap_end_s - float(location_timestamps_s[-1]))
    start_portion = portions[point_map[lap_start_point_index]]
    start_category = str(start_portion.get("category", start_portion.get("cat", "unknown")))
    category_times[start_category] = category_times.get(start_category, 0.0) + start_gap + end_gap
    for portion in portions:
        category = str(portion.get("category", portion.get("cat", "unknown")))
        category_distances[category] = category_distances.get(category, 0.0) + float(
            portion.get("length_m", portion.get("length", 0.0))
        )
    total_time = sum(category_times.values())
    if abs(total_time - (lap_end_s - lap_start_s)) > 1e-6:
        raise ValueError("Category time profile does not reconcile to the lap duration")
    category_speeds = {
        category: distance * 3.6 / category_times[category]
        for category, distance in category_distances.items()
        if category_times.get(category, 0.0) > 0
    }
    return {
        "category_times_s": category_times,
        "category_distances_m": category_distances,
        "category_speeds_kmh": category_speeds,
        "integrated_distance_m": total_distance,
        "distance_scale_to_track": sum(category_distances.values()) / total_distance,
        "lap_duration_s": lap_end_s - lap_start_s,
        "simulation_started": False,
        "scope": "offline_calibration_research_only",
    }


__all__ = [
    "align_gps_to_track_v137",
    "build_point_to_portion_map_v137",
    "build_category_time_profile_v137",
]
