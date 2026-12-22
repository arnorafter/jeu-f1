"""V170 — auditable inventory and derivative limits for available F1 telemetry.

Reads only the six original Australia qualifying laps already archived in V145.
Acceleration is derived from consecutive speed samples; it is not wheel force.
No production physics, rules, or coefficients are modified.
"""
from __future__ import annotations

from typing import Any

MAX_GAP_S = 0.75
KMH_TO_MPS = 1.0 / 3.6


def summarize_car_data_lap_v170(lap: dict[str, Any]) -> dict[str, Any]:
    samples = lap.get("samples")
    if not isinstance(samples, list) or len(samples) < 3:
        raise ValueError("At least three original car_data samples are required")
    parsed = []
    for row in samples:
        if not isinstance(row, (list, tuple)) or len(row) < 5:
            raise ValueError("Expected [timestamp_ms, speed_kmh, brake, throttle, gear]")
        parsed.append((int(row[0]), float(row[1]), float(row[2]), float(row[3]), int(row[4])))
    if any(b[0] <= a[0] for a, b in zip(parsed, parsed[1:])):
        raise ValueError("car_data timestamps must be strictly increasing")
    if any(not 0 <= row[2] <= 100 or not 0 <= row[3] <= 100 for row in parsed):
        raise ValueError("Brake and throttle channels must remain in [0, 100]")

    intervals = []
    excluded_gap_s = 0.0
    excluded_gap_count = 0
    for left, right in zip(parsed, parsed[1:]):
        dt = (right[0] - left[0]) / 1000.0
        if dt > MAX_GAP_S:
            excluded_gap_s += dt
            excluded_gap_count += 1
            continue
        # A speed derivative is an observed longitudinal acceleration proxy.
        accel = ((right[1] - left[1]) * KMH_TO_MPS) / dt
        intervals.append({"dt_s": dt, "accel_mps2": accel})
    if not intervals:
        raise ValueError("No valid intervals remain after dropout filtering")
    values = sorted(x["accel_mps2"] for x in intervals)
    def percentile(p: float) -> float:
        index = (len(values) - 1) * p
        lo, hi = int(index), min(int(index) + 1, len(values) - 1)
        return values[lo] + (values[hi] - values[lo]) * (index - lo)
    coverage = sum(x["dt_s"] for x in intervals)
    return {
        "driver_number": int(lap["driver_number"]),
        "lap_number": int(lap["lap_number"]),
        "sample_count": len(parsed),
        "valid_interval_count": len(intervals),
        "coverage_s": coverage,
        "excluded_gap_count": excluded_gap_count,
        "excluded_gap_s": excluded_gap_s,
        "acceleration_proxy_mps2": {
            "p05": percentile(0.05), "median": percentile(0.50),
            "p95": percentile(0.95), "minimum": values[0], "maximum": values[-1],
        },
        "source_channels": ["speed_kmh", "brake_pct", "throttle_pct", "gear"],
        "derived_channel": "longitudinal_acceleration_from_speed_derivative",
        "not_available_from_this_archive": [
            "engine_rpm", "wheel_torque", "engine_torque_map", "gear_ratios",
            "final_drive_ratio", "effective_wheel_radius", "brake_force_n",
            "tyre_friction_coefficient", "normal_load_n", "vehicle_mass_kg",
            "aerodynamic_drag_area_m2",
        ],
        "force_inference_allowed": False,
    }


def build_telemetry_source_inventory_v170(car_data_payload: dict[str, Any]) -> dict[str, Any]:
    laps = car_data_payload.get("laps")
    if not isinstance(laps, list) or len(laps) != 6:
        raise ValueError("V170 scope is exactly the six archived Australia reference laps")
    rows = [summarize_car_data_lap_v170(lap) for lap in laps]
    expected = {(1, 20), (55, 17), (11, 21), (16, 14), (4, 18), (81, 17)}
    actual = {(row["driver_number"], row["lap_number"]) for row in rows}
    if actual != expected:
        raise ValueError("Unexpected driver/lap set: refusing to relabel source data")
    return {
        "version": "V170",
        "source": "OpenF1 original car_data samples archived in V145",
        "session": "2024 Australian Grand Prix qualifying reference laps",
        "lap_count": len(rows),
        "drivers": sorted({row["driver_number"] for row in rows}),
        "raw_channels": ["timestamp_ms", "speed_kmh", "brake_pct", "throttle_pct", "gear"],
        "gps_source": "V146 original Location records: timestamp and planar x/y; 1,809 positions across the same six laps",
        "bulk_2024_archive": {
            "sessions": 30, "race_sessions": 24, "sprint_sessions": 6,
            "rows": 663877,
            "endpoints": ["drivers", "laps", "stints", "pit", "weather", "race_control", "intervals", "position"],
            "contains_high_frequency_car_data": False,
            "contains_high_frequency_location": False,
        },
        "lap_summaries": rows,
        "physics_boundary": {
            "speed_derivative": "measured-data-derived acceleration proxy, sensitive to sampling/noise",
            "throttle_pct": "driver input, not engine torque or wheel force",
            "brake_pct": "driver input, not brake pressure/force",
            "gear": "selected gear only; ratios are absent",
            "gps_xy": "planar position; can support geometric speed cross-check, not vertical load",
            "wheel_force_or_tyre_capacity": "not identifiable from the available archived channels",
        },
        "production_changes": False,
        "synthetic_data_used": False,
    }


__all__ = ["summarize_car_data_lap_v170", "build_telemetry_source_inventory_v170"]
