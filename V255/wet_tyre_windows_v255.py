"""V255 — track-wetness tyre windows by individual circuit portion.

The 0–20 dry, 30–60 intermediate and 70–100 wet windows are user-approved.
The gaps are intentional transition bands. This module ranks tyre-window fit;
it does not invent lap-time deltas or claim wet-tyre physics is integrated.
"""
from __future__ import annotations

import math
from typing import Any, Mapping, Sequence

from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

VERSION = "V255"
TYRE_WINDOWS = {
    "DRY": (0, 20),
    "INTERMEDIATE": (30, 60),
    "WET": (70, 100),
}
TRANSITION_BANDS = ((20, 30, ("DRY", "INTERMEDIATE")),
                    (60, 70, ("INTERMEDIATE", "WET")))


class WetTyreWindowError(ValueError):
    """Invalid wetness profile or unsupported circuit."""


def _validate_wetness(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise WetTyreWindowError(f"{label} must be a finite number from 0 to 100")
    if not 0 <= value <= 100:
        raise WetTyreWindowError(f"{label} must be from 0 to 100")
    return float(value)


def _distance_to_window(value: float, window: tuple[int, int]) -> float:
    low, high = window
    return float(low - value if value < low else value - high if value > high else 0.0)


def _portion_candidates(value: float) -> tuple[str, ...]:
    for low, high, pair in TRANSITION_BANDS:
        if low < value < high:
            distances = {name: _distance_to_window(value, TYRE_WINDOWS[name]) for name in pair}
            best = min(distances.values())
            return tuple(name for name in pair if abs(distances[name] - best) <= 1e-9)
    for name, (low, high) in TYRE_WINDOWS.items():
        if low <= value <= high:
            return (name,)
    raise WetTyreWindowError("Wetness value falls outside the approved 0..100 scale")


def assess_tyre_windows_by_portion_v255(
    gp: str,
    wetness_by_portion: Sequence[float],
) -> dict[str, Any]:
    """Compare dry/intermediate/wet windows over each actual V132 portion."""
    if gp not in OFFICIAL_GPS:
        raise WetTyreWindowError(f"Unknown official Grand Prix: {gp}")
    geometry = load_detailed_portion_geometry_v132()
    portions = geometry["portions_by_gp"][gp]
    if not isinstance(wetness_by_portion, (list, tuple)) or len(wetness_by_portion) != len(portions):
        raise WetTyreWindowError(
            f"{gp} requires exactly {len(portions)} wetness values, one for each circuit portion"
        )

    weighted_distance = {name: 0.0 for name in TYRE_WINDOWS}
    total_length = 0.0
    transition_count = 0
    transition_by_segment = {name: 0 for name in ("straight", "fast", "medium", "slow")}
    rows = []
    for portion, raw_value in zip(portions, wetness_by_portion):
        wetness = _validate_wetness(raw_value, f"{gp} portion {portion['number']} wetness")
        length = float(portion["length_m"])
        total_length += length
        distances = {
            name: _distance_to_window(wetness, window)
            for name, window in TYRE_WINDOWS.items()
        }
        for name, distance in distances.items():
            weighted_distance[name] += distance * length
        in_optimal_window = any(low <= wetness <= high for low, high in TYRE_WINDOWS.values())
        candidates = _portion_candidates(wetness)
        transition = not in_optimal_window
        if transition:
            transition_count += 1
            transition_by_segment[portion["segment"]] += 1
        rows.append({
            "portion": portion["number"],
            "segment": portion["segment"],
            "length_m": round(length, 3),
            "track_wetness": round(wetness, 2),
            "status": "TRANSITION" if transition else "OPTIMAL_WINDOW",
            "nearest_compounds": list(candidates),
            "distance_to_windows": {name: round(value, 3) for name, value in distances.items()},
        })

    if total_length <= 0:
        raise WetTyreWindowError("Circuit portion lengths must sum to a positive distance")
    mean_distance = {
        name: weighted_distance[name] / total_length for name in TYRE_WINDOWS
    }
    ordered = sorted(mean_distance, key=lambda name: (mean_distance[name], name))
    best = mean_distance[ordered[0]]
    second = mean_distance[ordered[1]]
    margin = second - best
    recommended = [name for name in ordered if abs(mean_distance[name] - best) <= 1e-9]

    by_segment = {}
    for segment in transition_by_segment:
        selected = [row for row in rows if row["segment"] == segment]
        by_segment[segment] = {
            "portion_count": len(selected),
            "transition_portion_count": transition_by_segment[segment],
            "mean_track_wetness": round(
                sum(row["track_wetness"] * row["length_m"] for row in selected)
                / max(sum(row["length_m"] for row in selected), 1e-9), 2
            ) if selected else None,
        }

    return {
        "version": VERSION,
        "gp": gp,
        "portion_count": len(portions),
        "total_track_length_m": round(total_length, 3),
        "tyre_windows": {name: list(bounds) for name, bounds in TYRE_WINDOWS.items()},
        "transition_bands": [
            {"open_interval": [low, high], "integer_values": [low + 1, high - 1], "between": list(pair)}
            for low, high, pair in TRANSITION_BANDS
        ],
        "recommended_compounds": recommended,
        "decision_status": "AMBIGUOUS" if len(recommended) > 1 else "CLEAR_BY_WINDOW_DISTANCE",
        "mean_distance_to_window_points": {name: round(value, 3) for name, value in mean_distance.items()},
        "decision_margin_points": round(margin, 3),
        "transition_portion_count": transition_count,
        "transition_portion_pct": round(100 * transition_count / len(portions), 2),
        "transition_counts_by_segment": by_segment,
        "portions": rows,
        "wet_physics_integrated": False,
        "lap_time_delta_calculated": False,
        "tyre_temperature_assessed": False,
        "temperature_status": "NOT_ASSESSED",
        "final_tyre_choice_available": False,
        "temperature_policy": (
            "Humidity-window fit is preliminary only. A cold intermediate or wet tyre "
            "may be below its operating range; no final compound choice is issued "
            "until compound-specific temperature ranges are sourced from the approved "
            "physical model and validated."
        ),
        "policy": "user_approved_wetness_windows_and_intentional_transition_gaps; no seconds invented",
    }


def expand_segment_wetness_v255(gp: str, wetness_by_segment: Mapping[str, float]) -> tuple[float, ...]:
    """Expand four segment-level water values onto the actual ordered portions."""
    if gp not in OFFICIAL_GPS:
        raise WetTyreWindowError(f"Unknown official Grand Prix: {gp}")
    expected = {"straight", "fast", "medium", "slow"}
    if not isinstance(wetness_by_segment, Mapping) or set(wetness_by_segment) != expected:
        raise WetTyreWindowError("Provide exactly straight, fast, medium and slow wetness values")
    checked = {key: _validate_wetness(value, f"{key} wetness") for key, value in wetness_by_segment.items()}
    portions = load_detailed_portion_geometry_v132()["portions_by_gp"][gp]
    return tuple(checked[row["segment"]] for row in portions)


__all__ = [
    "VERSION", "TYRE_WINDOWS", "TRANSITION_BANDS", "WetTyreWindowError",
    "assess_tyre_windows_by_portion_v255", "expand_segment_wetness_v255",
]
