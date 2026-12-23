"""V186 end-to-end interval allocation over projected geometry portions.

The module implements the documented priority and distance splitting. The
interval-centred local OLS acceleration remains a numerical candidate pending
proof of the exact historical V178 derivative.
"""
from __future__ import annotations
from typing import Iterable
import numpy as np
from V186.telemetry_event_window_v186 import interval_centered_signals
from V186.geometry_event_windows_v186 import (
    portion_labels_at_s, post_corner_zone_masks, post_corner_split_boundaries,
)
from V186.telemetry_geometry_pipeline_v186 import split_interval_at_boundaries

FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)
BRAKING_SPLIT_MPS2 = 22.222222


def classify_projected_intervals(timestamp_s: Iterable[float],
                                 speed_kmh: Iterable[float],
                                 throttle_pct: Iterable[float],
                                 brake: Iterable[float],
                                 rpm: Iterable[float],
                                 curvilinear_s_m: Iterable[float],
                                 portions: Iterable[dict],
                                 track_length_m: float,
                                 gps_valid: Iterable[bool] | None = None,
                                 max_interval_gap_s: float = 0.75,
                                 overlap_policy: str = "preserve",
                                 min_positive_acceleration_mps2: float = 0.0,
                                 medium_braking_min_mps2: float = 0.0,
                                 medium_braking_max_mps2: float | None = None,
                                 speed_filter: str = "none") -> dict:
    """Split each valid car_data interval over geometry and allocate it once."""
    t, speed, throttle, brake_values, rpm_values, s = (
        np.asarray(list(x), dtype=float) for x in
        (timestamp_s, speed_kmh, throttle_pct, brake, rpm, curvilinear_s_m)
    )
    n = len(t)
    if n < 3 or any(len(x) != n for x in (speed, throttle, brake_values, rpm_values, s)):
        raise ValueError("all telemetry arrays must have equal length >=3")
    if not all(np.isfinite(x).all() for x in (t, speed, throttle, brake_values, rpm_values)):
        raise ValueError("telemetry arrays must be finite")
    if np.any(np.diff(t) <= 0):
        raise ValueError("timestamps must be strictly increasing")
    if np.any((throttle < 0) | (throttle > 110)) or np.any(brake_values < 0):
        raise ValueError("throttle must be in [0,110] and brake non-negative")
    if overlap_policy not in {"preserve", "nearest_anchor", "out_first", "relaunch_first"}:
        raise ValueError("unknown overlap_policy")
    if not np.isfinite(min_positive_acceleration_mps2) or min_positive_acceleration_mps2 < 0:
        raise ValueError("minimum positive acceleration must be finite and non-negative")
    if not np.isfinite(medium_braking_min_mps2) or medium_braking_min_mps2 < 0 or medium_braking_min_mps2 >= BRAKING_SPLIT_MPS2:
        raise ValueError("medium braking minimum must be in [0, braking split)")
    if medium_braking_max_mps2 is not None and (not np.isfinite(medium_braking_max_mps2) or medium_braking_max_mps2 <= 0 or medium_braking_max_mps2 > BRAKING_SPLIT_MPS2):
        raise ValueError("medium braking maximum must be in (0, braking split]")
    gps_ok = np.ones(n, dtype=bool) if gps_valid is None else np.asarray(list(gps_valid), dtype=bool)
    if len(gps_ok) != n:
        raise ValueError("gps_valid must match the telemetry sample count")

    windows = interval_centered_signals(t, speed, brake_values, speed_filter=speed_filter)
    window_valid = windows["window_valid"].copy()
    for i, center in enumerate(windows["interval_center_s"]):
        ids = np.flatnonzero((t >= center-0.5) & (t <= center+0.5))
        if len(ids) == 0 or not gps_ok[ids].all():
            window_valid[i] = False

    boundaries = post_corner_split_boundaries(portions, track_length_m)
    totals = {key: 0.0 for key in FEATURES}
    counts = {key: 0 for key in FEATURES}
    total_valid_distance = 0.0
    classified_distance = 0.0
    ambiguous_overlap_distance = 0.0
    out_candidate_distance = 0.0
    relaunch_candidate_distance = 0.0
    excluded_gap_s = 0.0
    excluded_gps_intervals = 0
    window_valid_intervals = 0
    brake_active_intervals = 0
    braking_candidate_intervals = 0
    positive_acceleration_intervals = 0
    weighted_metrics = {key: {"acceleration": 0.0, "acceleration_weight": 0.0,
                              "deceleration": 0.0, "deceleration_weight": 0.0,
                              "throttle": 0.0, "speed": 0.0, "weight": 0.0}
                        for key in FEATURES}

    for i, dt in enumerate(np.diff(t)):
        if dt <= 0 or dt > max_interval_gap_s:
            if dt > max_interval_gap_s:
                excluded_gap_s += float(dt)
            continue
        if not gps_ok[i] or not gps_ok[i+1] or not np.isfinite(s[i:i+2]).all():
            excluded_gps_intervals += 1
            continue
        mean_speed = (speed[i] + speed[i+1]) / 2.0
        if mean_speed < 30 or mean_speed > 380 or rpm[i] <= 0 or rpm[i+1] <= 0:
            continue
        s0, s1 = float(s[i]), float(s[i+1])
        if s1 <= s0:
            raise ValueError("projected curvilinear distance must increase within each valid interval")
        # Physical distance comes from the synchronized GPS curvilinear path,
        # not speed*time. This keeps allocation tied to the projected trajectory.
        interval_distance = s1 - s0
        if not np.isfinite(interval_distance) or interval_distance <= 0:
            raise ValueError("GPS-projected interval distance must be finite and positive")
        total_valid_distance += interval_distance
        pieces = split_interval_at_boundaries(s0, s1, interval_distance, boundaries, track_length_m)
        valid_window = bool(window_valid[i])
        if valid_window:
            window_valid_intervals += 1
        acceleration = float(windows["acceleration_mps2"][i]) if valid_window else float("nan")
        brake_active = bool(windows["brake_active"][i]) if valid_window else False
        deceleration = -acceleration if valid_window else 0.0
        interval_throttle = (throttle[i] + throttle[i+1]) / 2.0
        if valid_window and brake_active:
            brake_active_intervals += 1
        if valid_window and brake_active and deceleration > 0:
            braking_candidate_intervals += 1
        if valid_window and acceleration > 0:
            positive_acceleration_intervals += 1

        for piece in pieces:
            distance = float(piece["distance_m"])
            midpoint = float(piece["midpoint_s_m"])
            geometry = str(portion_labels_at_s([midpoint], portions, track_length_m)[0])
            zones = post_corner_zone_masks([midpoint], portions, track_length_m)
            out_zone = bool(zones["acceleration_out_candidate"][0])
            relaunch_zone = bool(zones["acceleration_relaunch_candidate"][0])

            out_candidate = valid_window and acceleration >= min_positive_acceleration_mps2 and out_zone and interval_throttle >= 60.0
            relaunch_candidate = valid_window and acceleration >= min_positive_acceleration_mps2 and relaunch_zone and interval_throttle >= 95.0
            if out_candidate:
                out_candidate_distance += distance
            if relaunch_candidate:
                relaunch_candidate_distance += distance

            feature = None
            if brake_active and deceleration > 0:
                feature = "strong_braking" if deceleration >= BRAKING_SPLIT_MPS2 else ("medium_braking" if deceleration >= medium_braking_min_mps2 and (medium_braking_max_mps2 is None or deceleration < medium_braking_max_mps2) else None)
            elif geometry == "fast_corner":
                feature = "fast_corner"
            elif geometry == "slow_corner":
                feature = "slow_corner"
            elif out_candidate and relaunch_candidate:
                if overlap_policy == "nearest_anchor":
                    if (float(zones["distance_since_slow_anchor_m"][0]) <=
                            float(zones["distance_since_medium_anchor_m"][0])):
                        feature = "acceleration_out_corner"
                    else:
                        feature = "acceleration_relaunch"
                elif overlap_policy == "out_first":
                    feature = "acceleration_out_corner"
                elif overlap_policy == "relaunch_first":
                    feature = "acceleration_relaunch"
                else:
                    ambiguous_overlap_distance += distance
            elif out_candidate:
                feature = "acceleration_out_corner"
            elif relaunch_candidate:
                feature = "acceleration_relaunch"

            if feature:
                totals[feature] += distance
                counts[feature] += 1
                classified_distance += distance
                metrics = weighted_metrics[feature]
                metrics["throttle"] += interval_throttle * distance
                metrics["speed"] += mean_speed * distance
                metrics["weight"] += distance
                if valid_window:
                    if feature in {"strong_braking", "medium_braking"}:
                        metrics["deceleration"] += deceleration * distance
                        metrics["deceleration_weight"] += distance
                    else:
                        metrics["acceleration"] += acceleration * distance
                        metrics["acceleration_weight"] += distance
            elif not (out_candidate and relaunch_candidate):
                pass

    if abs(sum(totals.values()) - classified_distance) > 0.01:
        raise ArithmeticError("six-feature allocation failed distance conservation")
    feature_means = {}
    for key, values in weighted_metrics.items():
        weight = values["weight"]
        feature_means[key] = {
            "mean_acceleration_mps2": round(values["acceleration"] / values["acceleration_weight"], 4) if values["acceleration_weight"] else 0.0,
            "mean_deceleration_mps2": round(values["deceleration"] / values["deceleration_weight"], 4) if values["deceleration_weight"] else 0.0,
            "mean_throttle_pct": round(values["throttle"] / weight, 3) if weight else 0.0,
            "mean_speed_kmh": round(values["speed"] / weight, 3) if weight else 0.0,
        }
    return {
        "version": "V186-projected-interval-allocation-0.3",
        "overlap_policy": overlap_policy,
        "feature_distance_m": {k: round(v, 3) for k, v in totals.items()},
        "feature_piece_count": counts,
        "feature_means": feature_means,
        "valid_distance_m": round(total_valid_distance, 3),
        "classified_distance_m": round(classified_distance, 3),
        "unclassified_distance_m": round(total_valid_distance-classified_distance, 3),
        "out_candidate_distance_m": round(out_candidate_distance, 3),
        "relaunch_candidate_distance_m": round(relaunch_candidate_distance, 3),
        "ambiguous_overlap_distance_m": round(ambiguous_overlap_distance, 3),
        "window_valid_intervals": window_valid_intervals,
        "brake_active_intervals": brake_active_intervals,
        "braking_candidate_intervals": braking_candidate_intervals,
        "positive_acceleration_intervals": positive_acceleration_intervals,
        "excluded_gap_s": round(excluded_gap_s, 3),
        "excluded_gps_intervals": excluded_gps_intervals,
        "historical_reproduction_status": "NOT_YET_REPRODUCED",
        "braking_split_mps2": BRAKING_SPLIT_MPS2,
        "medium_braking_min_mps2": medium_braking_min_mps2,
        "medium_braking_max_mps2": medium_braking_max_mps2,
        "minimum_positive_acceleration_mps2": min_positive_acceleration_mps2,
        "acceleration_derivative": "interval-centred local OLS candidate",
        "speed_filter": speed_filter,
    }


__all__ = ["FEATURES", "BRAKING_SPLIT_MPS2", "classify_projected_intervals"]
