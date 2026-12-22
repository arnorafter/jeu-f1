"""V186 reconstructed six-feature telemetry classifier.

This is a new, explicit implementation from the surviving V177/V178 written
specification. It is not claimed to be the missing historical generator.
Inputs must already be synchronized onto a common time axis.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable

FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)
BRAKING_SPLIT_MPS2 = 22.222222
WINDOW_HALF_WIDTH_S = 0.5
MAX_SAMPLE_GAP_S = 0.75


def _window_indices(times: list[float], center: float) -> list[int]:
    return [i for i, t in enumerate(times)
            if center - WINDOW_HALF_WIDTH_S <= t <= center + WINDOW_HALF_WIDTH_S]


def classify_six_features(samples: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Classify synchronized telemetry intervals into six exclusive features.

    Required sample keys:
      timestamp_s, speed_kmh, throttle_pct, brake_pct, deceleration_mps2,
      acceleration_mps2, geometry_class ("fast_corner", "slow_corner", or
      "other"), post_corner_zone ("out_corner", "relaunch", or "none"),
      throttle_delta_pct.

    The deceleration input is a positive magnitude while braking. Each
    consecutive sample pair defines one interval; its distance is trapezoidal
    mean speed multiplied by elapsed time. Gaps above 0.75s are excluded.
    The centered brake window must span 0.75–1.25s and contain no internal
    sample gap above 0.75s. Priority is braking, corner, then acceleration.
    """
    rows = [dict(x) for x in samples]
    if len(rows) < 3:
        raise ValueError("at least three synchronized samples are required")
    required = {
        "timestamp_s", "speed_kmh", "throttle_pct", "brake_pct",
        "deceleration_mps2", "acceleration_mps2", "geometry_class",
        "post_corner_zone", "throttle_delta_pct",
    }
    for i, row in enumerate(rows):
        missing = required - row.keys()
        if missing:
            raise ValueError(f"sample {i} missing keys: {sorted(missing)}")
        for key in required - {"geometry_class", "post_corner_zone"}:
            row[key] = float(row[key])
        if not 0 <= row["throttle_pct"] <= 100 or not 0 <= row["brake_pct"] <= 100:
            raise ValueError("throttle_pct and brake_pct must be in [0, 100]")
        if row["speed_kmh"] < 0:
            raise ValueError("speed_kmh cannot be negative")
        if row["geometry_class"] not in {"fast_corner", "slow_corner", "other"}:
            raise ValueError("unknown geometry_class")
        if row["post_corner_zone"] not in {"out_corner", "relaunch", "none"}:
            raise ValueError("unknown post_corner_zone")
    times = [r["timestamp_s"] for r in rows]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("timestamps must be strictly increasing")

    # Determine brake activity and the measured deceleration for each sample
    # using the centered approximately one-second evidence window.
    brake_active = [False] * len(rows)
    smooth_decel = [0.0] * len(rows)
    for i, t in enumerate(times):
        ids = _window_indices(times, t)
        if len(ids) < 2:
            continue
        span = times[ids[-1]] - times[ids[0]]
        gaps = [times[j + 1] - times[j] for j in range(ids[0], ids[-1])]
        if not 0.75 <= span <= 1.25 or (gaps and max(gaps) > MAX_SAMPLE_GAP_S):
            continue
        brake_active[i] = sum(rows[j]["brake_pct"] > 0 for j in ids) / len(ids) >= 0.5
        values = [rows[j]["deceleration_mps2"] for j in ids if rows[j]["deceleration_mps2"] > 0]
        smooth_decel[i] = sum(values) / len(values) if values else 0.0

    totals = defaultdict(float)
    interval_counts = defaultdict(int)
    excluded_gap_s = 0.0
    classified_distance = 0.0
    total_valid_distance = 0.0
    for i in range(len(rows) - 1):
        left, right = rows[i], rows[i + 1]
        dt = right["timestamp_s"] - left["timestamp_s"]
        if dt > MAX_SAMPLE_GAP_S:
            excluded_gap_s += dt
            continue
        speed = (left["speed_kmh"] + right["speed_kmh"]) / 2.0
        distance = speed / 3.6 * dt
        if speed <= 0:
            continue
        total_valid_distance += distance
        # Mid-interval sample fields are the interval's synchronized label.
        j = i if abs(left["timestamp_s"] - right["timestamp_s"]) < 1e-9 else i
        feature = None
        active_brake = brake_active[i] or brake_active[i + 1]
        decel = max(smooth_decel[i], smooth_decel[i + 1])
        if active_brake and decel > 0:
            feature = "strong_braking" if decel >= BRAKING_SPLIT_MPS2 else "medium_braking"
        elif left["geometry_class"] == "fast_corner" or right["geometry_class"] == "fast_corner":
            feature = "fast_corner"
        elif left["geometry_class"] == "slow_corner" or right["geometry_class"] == "slow_corner":
            feature = "slow_corner"
        else:
            accel = (left["acceleration_mps2"] + right["acceleration_mps2"]) / 2.0
            throttle = (left["throttle_pct"] + right["throttle_pct"]) / 2.0
            throttle_delta = max(left["throttle_delta_pct"], right["throttle_delta_pct"])
            zones = {left["post_corner_zone"], right["post_corner_zone"]}
            if accel > 0 and "out_corner" in zones and throttle_delta >= 10.0:
                feature = "acceleration_out_corner"
            elif accel > 0 and "relaunch" in zones and throttle >= 95.0:
                feature = "acceleration_relaunch"
        if feature:
            totals[feature] += distance
            interval_counts[feature] += 1
            classified_distance += distance

    result = {key: round(totals[key], 3) for key in FEATURES}
    if abs(sum(result.values()) - classified_distance) > 0.01:
        raise ArithmeticError("exclusive feature distance conservation failed")
    return {
        "version": "V186-reconstruction-0.1",
        "feature_distance_m": result,
        "feature_interval_count": dict(interval_counts),
        "valid_distance_m": round(total_valid_distance, 3),
        "classified_distance_m": round(classified_distance, 3),
        "unclassified_distance_m": round(total_valid_distance - classified_distance, 3),
        "excluded_gap_s": round(excluded_gap_s, 3),
        "exclusive_assignment": True,
        "historical_reproduction_status": "NOT_YET_REPRODUCED",
        "frozen_braking_split_mps2": BRAKING_SPLIT_MPS2,
    }


__all__ = ["FEATURES", "BRAKING_SPLIT_MPS2", "classify_six_features"]
