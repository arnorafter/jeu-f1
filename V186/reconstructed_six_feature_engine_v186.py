"""V186 provisional six-feature classifier using interval-centred telemetry windows.

Geometry labels and post-corner zones must already be projected onto the
synchronized car_data intervals. The exact historical V178 derivative and
overlap arbitration remain unproven.
"""
from __future__ import annotations
from collections import defaultdict
from typing import Any, Iterable
from V186.telemetry_event_window_v186 import interval_centered_signals

FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)
BRAKING_SPLIT_MPS2 = 22.222222
MAX_SAMPLE_GAP_S = 0.75


def classify_six_features(samples: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Classify synchronized telemetry intervals with exclusive priority.

    Required keys per sample: timestamp_s, speed_kmh, throttle_pct, brake_pct,
    geometry_class and post_corner_zone. The interval-centred local OLS slope
    is an explicit numerical candidate, not claimed as V178's lost derivative.
    """
    rows = [dict(x) for x in samples]
    if len(rows) < 3:
        raise ValueError("at least three synchronized samples are required")
    required = {"timestamp_s", "speed_kmh", "throttle_pct", "brake_pct",
                "geometry_class", "post_corner_zone"}
    for i, row in enumerate(rows):
        missing = required - row.keys()
        if missing:
            raise ValueError(f"sample {i} missing keys: {sorted(missing)}")
        for key in ("timestamp_s", "speed_kmh", "throttle_pct", "brake_pct"):
            row[key] = float(row[key])
        if not 0 <= row["throttle_pct"] <= 100 or row["brake_pct"] < 0:
            raise ValueError("throttle_pct must be in [0,100] and brake_pct non-negative")
        if row["speed_kmh"] < 0:
            raise ValueError("speed_kmh cannot be negative")
        if row["geometry_class"] not in {"fast_corner", "slow_corner", "other"}:
            raise ValueError("unknown geometry_class")
        if row["post_corner_zone"] not in {"out_corner", "relaunch", "both", "none"}:
            raise ValueError("unknown post_corner_zone")

    times = [r["timestamp_s"] for r in rows]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("timestamps must be strictly increasing")
    speed = [r["speed_kmh"] for r in rows]
    brake = [r["brake_pct"] for r in rows]
    windows = interval_centered_signals(times, speed, brake)

    totals = defaultdict(float)
    interval_counts = defaultdict(int)
    excluded_gap_s = 0.0
    classified_distance = 0.0
    total_valid_distance = 0.0
    ambiguous_overlap_distance = 0.0
    for i in range(len(rows)-1):
        left, right = rows[i], rows[i+1]
        dt = right["timestamp_s"] - left["timestamp_s"]
        if dt > MAX_SAMPLE_GAP_S:
            excluded_gap_s += dt
            continue
        mean_speed = (left["speed_kmh"] + right["speed_kmh"]) / 2.0
        if mean_speed < 30 or mean_speed > 380:
            continue
        distance = mean_speed / 3.6 * dt
        total_valid_distance += distance
        feature = None
        window_valid = bool(windows["window_valid"][i])
        acceleration = float(windows["acceleration_mps2"][i]) if window_valid else float("nan")
        brake_active = bool(windows["brake_active"][i]) if window_valid else False
        deceleration = -acceleration if window_valid else 0.0
        throttle = (left["throttle_pct"] + right["throttle_pct"]) / 2.0
        zones = {left["post_corner_zone"], right["post_corner_zone"]}

        if brake_active and deceleration > 0:
            feature = ("strong_braking" if deceleration >= BRAKING_SPLIT_MPS2
                       else "medium_braking")
        elif left["geometry_class"] == "fast_corner" or right["geometry_class"] == "fast_corner":
            feature = "fast_corner"
        elif left["geometry_class"] == "slow_corner" or right["geometry_class"] == "slow_corner":
            feature = "slow_corner"
        elif window_valid and acceleration > 0:
            overlap = ("both" in zones or
                       ("out_corner" in zones and "relaunch" in zones))
            if overlap:
                ambiguous_overlap_distance += distance
            elif "out_corner" in zones and throttle >= 60.0:
                feature = "acceleration_out_corner"
            elif "relaunch" in zones and throttle >= 95.0:
                feature = "acceleration_relaunch"

        if feature:
            totals[feature] += distance
            interval_counts[feature] += 1
            classified_distance += distance

    result = {key: round(totals[key], 3) for key in FEATURES}
    if abs(sum(result.values()) - classified_distance) > 0.01:
        raise ArithmeticError("exclusive feature distance conservation failed")
    return {
        "version": "V186-reconstruction-0.2-interval-windows",
        "feature_distance_m": result,
        "feature_interval_count": dict(interval_counts),
        "valid_distance_m": round(total_valid_distance, 3),
        "classified_distance_m": round(classified_distance, 3),
        "unclassified_distance_m": round(total_valid_distance-classified_distance, 3),
        "ambiguous_overlap_distance_m": round(ambiguous_overlap_distance, 3),
        "excluded_gap_s": round(excluded_gap_s, 3),
        "exclusive_assignment": True,
        "historical_reproduction_status": "NOT_YET_REPRODUCED",
        "frozen_braking_split_mps2": BRAKING_SPLIT_MPS2,
        "acceleration_derivative": "interval-centred local OLS candidate",
    }


__all__ = ["FEATURES", "BRAKING_SPLIT_MPS2", "classify_six_features"]
