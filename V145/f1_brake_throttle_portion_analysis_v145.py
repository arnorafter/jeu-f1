"""V145 — brake/throttle exposure on the existing physical portions.

Offline research only. Every telemetry time interval is allocated exactly once
across the existing V132 portion geometry; no new or overlapping portions are
created. This module does not change production chronos or coefficients.
"""
from __future__ import annotations

import math
from typing import Any, Sequence

from V137.f1_gps_portion_alignment_v137 import build_point_to_portion_map_v137
from V138.f1_gps_sample_projection_v138 import transform_gps_points_v138


def _project(point: tuple[float, float], a: tuple[float, float], b: tuple[float, float]):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length_sq = dx * dx + dy * dy
    fraction = 0.0 if length_sq == 0 else ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / length_sq
    fraction = min(1.0, max(0.0, fraction))
    projected = (a[0] + fraction * dx, a[1] + fraction * dy)
    return fraction, math.hypot(point[0] - projected[0], point[1] - projected[1])


def _interpolate_point(
    times: Sequence[float],
    points: Sequence[tuple[float, float]],
    target: float,
    max_extrapolation_s: float = 0.75,
    max_gap_s: float = 0.75,
):
    if target < times[0]:
        delta = times[0] - target
        if delta > max_extrapolation_s:
            raise ValueError("car_data starts too far before the GPS time range")
        span = times[1] - times[0]
        if span > max_gap_s:
            raise ValueError("GPS interpolation crosses an oversized gap")
        f = (target - times[0]) / span
        return (points[0][0] + f * (points[1][0] - points[0][0]),
                points[0][1] + f * (points[1][1] - points[0][1]))
    if target > times[-1]:
        delta = target - times[-1]
        if delta > max_extrapolation_s:
            raise ValueError("car_data ends too far after the GPS time range")
        span = times[-1] - times[-2]
        if span > max_gap_s:
            raise ValueError("GPS interpolation crosses an oversized gap")
        f = (target - times[-2]) / span
        return (points[-2][0] + f * (points[-1][0] - points[-2][0]),
                points[-2][1] + f * (points[-1][1] - points[-2][1]))
    lo, hi = 0, len(times) - 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if times[mid] <= target:
            lo = mid
        else:
            hi = mid
    if abs(target - times[lo]) <= 1e-9:
        return points[lo]
    if abs(target - times[hi]) <= 1e-9:
        return points[hi]
    span = times[hi] - times[lo]
    if span > max_gap_s:
        raise ValueError("GPS interpolation crosses an oversized gap")
    f = (target - times[lo]) / span
    return (points[lo][0] + f * (points[hi][0] - points[lo][0]),
            points[lo][1] + f * (points[hi][1] - points[lo][1]))


def _nearest_segment(point, track_points):
    best = None
    for index, start in enumerate(track_points):
        end = track_points[(index + 1) % len(track_points)]
        fraction, error = _project(point, start, end)
        candidate = (error, index, fraction)
        if best is None or candidate[0] < best[0]:
            best = candidate
    return best[1], best[2], best[0]


def map_car_data_exposure_to_portions_v145(
    *,
    track_points: Sequence[tuple[float, float]],
    gps_points: Sequence[tuple[float, float]],
    gps_timestamps_s: Sequence[float],
    alignment: dict[str, Any],
    portions: Sequence[dict[str, Any]],
    car_data_samples: Sequence[dict[str, Any]],
    max_sample_gap_s: float = 0.75,
    max_gps_interpolation_gap_s: float = 0.75,
) -> dict[str, Any]:
    """Project car_data samples through GPS time and allocate each interval once.

    Required car_data fields: timestamp_s, brake (0..100), throttle (0..100),
    speed (km/h). Values are integrated over time; an interval crossing a
    physical portion boundary is split by track distance, never duplicated.
    """
    if len(track_points) < 3 or len(gps_points) < 2 or len(car_data_samples) < 2:
        raise ValueError("track, GPS and car_data series are too short")
    if len(gps_points) != len(gps_timestamps_s):
        raise ValueError("GPS point and timestamp counts must match")
    gps_times = [float(x) for x in gps_timestamps_s]
    if any(not math.isfinite(x) for x in gps_times) or any(b <= a for a, b in zip(gps_times, gps_times[1:])):
        raise ValueError("GPS timestamps must be finite and strictly increasing")

    driver_numbers = [row.get("driver_number") for row in car_data_samples if row.get("driver_number") is not None]
    if driver_numbers and (
        len(driver_numbers) != len(car_data_samples)
        or len(set(driver_numbers)) != 1
    ):
        raise ValueError("car_data samples must carry one consistent driver_number")
    driver_number = driver_numbers[0] if driver_numbers else None

    samples = []
    for row in car_data_samples:
        values = [float(row[key]) for key in ("timestamp_s", "brake", "throttle", "speed")]
        if not all(math.isfinite(x) for x in values):
            raise ValueError("car_data values must be finite")
        timestamp, brake, throttle, speed = values
        if not (0 <= brake <= 100 and 0 <= throttle <= 100 and speed >= 0):
            raise ValueError("brake/throttle must be 0..100 and speed must be non-negative")
        samples.append({
            "driver_number": driver_number,
            "timestamp_s": timestamp, "brake": brake,
            "throttle": throttle, "speed": speed,
        })
    car_times = [x["timestamp_s"] for x in samples]
    if any(b <= a for a, b in zip(car_times, car_times[1:])):
        raise ValueError("car_data timestamps must be strictly increasing")
    if car_times[0] < gps_times[0] - 0.75 or car_times[-1] > gps_times[-1] + 0.75:
        raise ValueError("car_data timestamps exceed the 0.75s GPS boundary extrapolation limit")

    if not math.isfinite(float(max_sample_gap_s)) or max_sample_gap_s <= 0:
        raise ValueError("max_sample_gap_s must be finite and positive")
    if not math.isfinite(float(max_gps_interpolation_gap_s)) or max_gps_interpolation_gap_s <= 0:
        raise ValueError("max_gps_interpolation_gap_s must be finite and positive")

    point_map = build_point_to_portion_map_v137(len(track_points), portions)
    transformed_gps = transform_gps_points_v138(gps_points, alignment)
    segment_lengths = [
        math.hypot(track_points[(i + 1) % len(track_points)][0] - p[0],
                   track_points[(i + 1) % len(track_points)][1] - p[1])
        for i, p in enumerate(track_points)
    ]
    if any(not math.isfinite(x) or x <= 0 for x in segment_lengths):
        raise ValueError("track segments must have finite positive lengths")
    direction = alignment.get("direction", "forward")
    if direction not in ("forward", "reverse"):
        raise ValueError("alignment direction must be forward or reverse")
    if direction == "forward":
        travel_lengths = segment_lengths
        travel_portions = [point_map[i] for i in range(len(track_points))]
    else:
        travel_lengths = [segment_lengths[(len(track_points) - 1 - i) % len(track_points)]
                          for i in range(len(track_points))]
        travel_portions = [point_map[(len(track_points) - 1 - i) % len(track_points)]
                           for i in range(len(track_points))]
    cumulative = [0.0]
    for length in travel_lengths:
        cumulative.append(cumulative[-1] + length)
    track_length = cumulative[-1]

    projected = []
    max_projection_error = 0.0
    for sample in samples:
        try:
            xy = _interpolate_point(
                gps_times, transformed_gps, sample["timestamp_s"],
                max_gap_s=max_gps_interpolation_gap_s,
            )
        except ValueError as exc:
            if "GPS interpolation crosses an oversized gap" not in str(exc):
                raise
            projected.append(None)
            continue
        segment, fraction, error = _nearest_segment(xy, track_points)
        max_projection_error = max(max_projection_error, error)
        if direction == "forward":
            position = cumulative[segment] + fraction * travel_lengths[segment]
        else:
            reverse_segment = (len(track_points) - 1 - segment) % len(track_points)
            position = cumulative[reverse_segment] + (1.0 - fraction) * travel_lengths[reverse_segment]
        projected.append({"position_m": position, "segment": segment, "fraction": fraction})

    totals: dict[int, dict[str, float | int]] = {}
    interval_count = 0
    excluded_interval_count = 0
    excluded_interval_s = 0.0
    excluded_gps_gap_interval_count = 0
    excluded_gps_gap_interval_s = 0.0
    for i, (left, right) in enumerate(zip(samples, samples[1:])):
        dt = right["timestamp_s"] - left["timestamp_s"]
        if dt > max_sample_gap_s:
            excluded_interval_count += 1
            excluded_interval_s += dt
            continue
        if projected[i] is None or projected[i + 1] is None:
            excluded_interval_count += 1
            excluded_interval_s += dt
            excluded_gps_gap_interval_count += 1
            excluded_gps_gap_interval_s += dt
            continue
        start = projected[i]["position_m"]
        end = projected[i + 1]["position_m"]
        if end < start:
            end += track_length
        distance = end - start
        if distance > track_length + 1e-7:
            raise ValueError("adjacent telemetry samples cannot span more than one lap")
        brake = (left["brake"] + right["brake"]) / 200.0
        throttle = (left["throttle"] + right["throttle"]) / 2.0
        speed = (left["speed"] + right["speed"]) / 2.0

        allocations: dict[int, float] = {}
        if distance <= 1e-10:
            allocations[travel_portions[projected[i]["segment"] if direction == "forward"
                                       else (len(track_points) - 1 - projected[i]["segment"]) % len(track_points)]] = dt
        else:
            cursor = start
            while cursor < end - 1e-10:
                lap_cursor = cursor % track_length
                lo, hi = 0, len(travel_lengths)
                while lo < hi:
                    mid = (lo + hi) // 2
                    if cumulative[mid + 1] <= lap_cursor + 1e-10:
                        lo = mid + 1
                    else:
                        hi = mid
                segment = min(lo, len(travel_lengths) - 1)
                step = min(end - cursor, cumulative[segment + 1] - lap_cursor)
                if step <= 1e-12:
                    raise ArithmeticError("portion interval allocation made no progress")
                portion_index = travel_portions[segment]
                allocations[portion_index] = allocations.get(portion_index, 0.0) + step / distance * dt
                cursor += step

        for portion_index, allocated_dt in allocations.items():
            entry = totals.setdefault(portion_index, {
                "duration_s": 0.0, "brake_active_s": 0.0,
                "throttle_integral_pct_s": 0.0, "low_throttle_s": 0.0,
                "speed_integral_kmh_s": 0.0, "interval_count": 0,
            })
            entry["duration_s"] += allocated_dt
            entry["brake_active_s"] += allocated_dt * brake
            entry["throttle_integral_pct_s"] += allocated_dt * throttle
            if throttle < 50.0:
                entry["low_throttle_s"] += allocated_dt
            entry["speed_integral_kmh_s"] += allocated_dt * speed
            entry["interval_count"] += 1
        interval_count += 1

    per_portion = []
    for index in sorted(totals):
        row = dict(totals[index])
        duration = float(row["duration_s"])
        row.update({
            "portion_index": index,
            "duration_s": duration,
            "brake_fraction": float(row["brake_active_s"]) / duration if duration else 0.0,
            "mean_throttle_pct": float(row["throttle_integral_pct_s"]) / duration if duration else 0.0,
            "low_throttle_fraction": float(row["low_throttle_s"]) / duration if duration else 0.0,
            "mean_speed_kmh": float(row["speed_integral_kmh_s"]) / duration if duration else 0.0,
        })
        per_portion.append(row)
    expected = sum(
        right - left for index, (left, right) in enumerate(zip(car_times, car_times[1:]))
        if right - left <= max_sample_gap_s
        and projected[index] is not None
        and projected[index + 1] is not None
    )
    allocated = sum(float(x["duration_s"]) for x in per_portion)
    if not math.isclose(allocated, expected, rel_tol=1e-10, abs_tol=1e-8):
        raise ArithmeticError("V145 allocation failed to conserve telemetry time")
    return {
        "version": "V145",
        "driver_number": samples[0].get("driver_number"),
        "interval_count": interval_count,
        "excluded_interval_count": excluded_interval_count,
        "excluded_interval_s": excluded_interval_s,
        "excluded_gps_gap_interval_count": excluded_gps_gap_interval_count,
        "excluded_gps_gap_interval_s": excluded_gps_gap_interval_s,
        "max_sample_gap_s": max_sample_gap_s,
        "max_gps_interpolation_gap_s": max_gps_interpolation_gap_s,
        "car_data_sample_count": len(samples),
        "portion_count_with_exposure": len(per_portion),
        "elapsed_s": expected,
        "allocated_elapsed_s": allocated,
        "time_conserved": True,
        "max_projection_error_m": max_projection_error,
        "portions": per_portion,
        "scope": "offline_calibration_research_only",
        "production_chronos_modified": False,
        "game_rules_modified": False,
    }


def compare_six_pilot_portion_signatures_v145(
    lap_reports: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Compare portion time gaps and pedal/speed signatures across six pilots.

    A 'dominant_signature' is a diagnostic association, not proof of causation.
    A portion is compared only once by its stable physical portion_index.
    """
    if len(lap_reports) != 6:
        raise ValueError("exactly six distinct pilot lap reports are required")
    drivers = [row["driver_number"] for row in lap_reports]
    if len(set(drivers)) != 6:
        raise ValueError("the six reports must belong to six distinct drivers")
    by_driver = {}
    for report in lap_reports:
        exposures = {int(x["portion_index"]): x for x in report["exposures"]["portions"]}
        times = {int(k): float(v) for k, v in report["portion_times_s"].items()}
        by_driver[report["driver_number"]] = (times, exposures)
    common = set.intersection(*(set(times) & set(exposures) for times, exposures in by_driver.values()))
    results = []
    for portion_index in sorted(common):
        times = {driver: by_driver[driver][0][portion_index] for driver in drivers}
        best_time = min(times.values())
        brake = {d: float(by_driver[d][1][portion_index]["brake_fraction"]) for d in drivers}
        low = {d: float(by_driver[d][1][portion_index]["low_throttle_fraction"]) for d in drivers}
        speed = {d: float(by_driver[d][1][portion_index]["mean_speed_kmh"]) for d in drivers}
        ranked = []
        for driver in drivers:
            scores = {
                "freinage": brake[driver] - min(brake.values()),
                "remise_des_gaz": low[driver] - min(low.values()),
                "passage_en_courbe": max(speed.values()) - speed[driver],
            }
            highest_score = max(scores.values())
            if highest_score <= 1e-12:
                cause = "aucune_difference_mesuree"
            else:
                leaders = [
                    name for name, score in scores.items()
                    if math.isclose(score, highest_score, rel_tol=0.0, abs_tol=1e-12)
                ]
                cause = leaders[0] if len(leaders) == 1 else "signatures_mixtes"
            ranked.append({
                "driver_number": driver,
                "portion_time_s": times[driver],
                "gap_to_fastest_s": times[driver] - best_time,
                "brake_fraction": brake[driver],
                "low_throttle_fraction": low[driver],
                "mean_speed_kmh": speed[driver],
                "diagnostic_scores": scores,
                "dominant_signature": cause,
            })
        results.append({
            "portion_index": portion_index,
            "fastest_portion_time_s": best_time,
            "drivers": ranked,
        })
    return {
        "version": "V145",
        "distinct_physical_portions_compared": len(results),
        "driver_count": 6,
        "portions": results,
        "interpretation": "dominant_signature ranks observable differences; it is not a causal time-loss estimate.",
        "production_chronos_modified": False,
    }


__all__ = [
    "map_car_data_exposure_to_portions_v145",
    "compare_six_pilot_portion_signatures_v145",
]
