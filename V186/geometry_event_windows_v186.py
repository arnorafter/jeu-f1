"""V186 circular post-corner masks derived from ordered geometry portions."""
from __future__ import annotations
from typing import Iterable
import numpy as np


def _validate_portions(portions: Iterable[dict], track_length_m: float):
    rows = sorted((dict(p) for p in portions), key=lambda p: float(p["start_m"]))
    if not rows or track_length_m <= 0:
        raise ValueError("portions and a positive track length are required")
    starts = np.asarray([float(p["start_m"]) for p in rows])
    lengths = np.asarray([float(p["length_m"]) for p in rows])
    if not np.isfinite(starts).all() or not np.isfinite(lengths).all() or np.any(lengths <= 0):
        raise ValueError("portion geometry must be finite with positive lengths")
    if abs(starts[0]) > 1e-3 or abs(starts[-1] + lengths[-1] - track_length_m) > 1.0:
        raise ValueError("portions must cover the closed track from zero to track length")
    if np.any(np.abs((starts[1:] - (starts[:-1] + lengths[:-1]))) > 1.0):
        raise ValueError("successive portions contain a gap or overlap above 1m")
    return rows, starts, lengths


def _distance_since_previous(position: float, anchor_ends: np.ndarray, track_length_m: float) -> float:
    if len(anchor_ends) == 0:
        return float("inf")
    j = int(np.searchsorted(anchor_ends, position, side="right") - 1)
    anchor = anchor_ends[j] if j >= 0 else anchor_ends[-1] - track_length_m
    return float(position - anchor)


def post_corner_zone_masks(s_m: Iterable[float], portions: Iterable[dict],
                           track_length_m: float, out_window_m: float = 250.0,
                           relaunch_window_m: float = 120.0) -> dict[str, np.ndarray]:
    """Return separate V178 candidate masks; overlaps are preserved, never arbitrated."""
    rows, _, lengths = _validate_portions(portions, track_length_m)
    ends = np.asarray([float(p["start_m"]) + float(p["length_m"]) for p in rows])
    slow_ends = np.sort(np.asarray([
        end for p, end in zip(rows, ends)
        if p["type"] == "Virage lent" and float(p["radius_median_m"]) < 80.0
    ], dtype=float))
    medium_ends = np.sort(np.asarray([
        end for p, end in zip(rows, ends)
        if p["type"] == "Virage moyen" and 80.0 <= float(p["radius_median_m"]) <= 250.0
    ], dtype=float))
    positions = np.mod(np.asarray(list(s_m), dtype=float), track_length_m)
    if not np.isfinite(positions).all():
        raise ValueError("curvilinear positions must be finite")
    since_slow = np.asarray([_distance_since_previous(x, slow_ends, track_length_m) for x in positions])
    since_medium = np.asarray([_distance_since_previous(x, medium_ends, track_length_m) for x in positions])
    out_mask = (since_slow >= 0) & (since_slow <= out_window_m)
    relaunch_mask = (since_medium >= 0) & (since_medium <= relaunch_window_m)
    return {
        "acceleration_out_candidate": out_mask,
        "acceleration_relaunch_candidate": relaunch_mask,
        "overlap_candidate": out_mask & relaunch_mask,
        "distance_since_slow_anchor_m": since_slow,
        "distance_since_medium_anchor_m": since_medium,
        "slow_anchor_count": np.asarray([len(slow_ends)]),
        "medium_anchor_count": np.asarray([len(medium_ends)]),
    }


def portion_labels_at_s(s_m: Iterable[float], portions: Iterable[dict],
                        track_length_m: float) -> np.ndarray:
    """Map positions to fast_corner, slow_corner or other geometry labels."""
    rows, starts, _ = _validate_portions(portions, track_length_m)
    positions = np.mod(np.asarray(list(s_m), dtype=float), track_length_m)
    indices = np.searchsorted(starts, positions, side="right") - 1
    indices = np.maximum(indices, 0)
    labels = []
    for i in indices:
        kind = rows[int(i)]["type"]
        labels.append("fast_corner" if kind == "Virage rapide" else
                      "slow_corner" if kind == "Virage lent" else "other")
    return np.asarray(labels, dtype=object)


def post_corner_split_boundaries(portions: Iterable[dict], track_length_m: float,
                                 out_window_m: float = 250.0,
                                 relaunch_window_m: float = 120.0) -> np.ndarray:
    """All physical portion and post-corner window boundaries for interval splitting."""
    rows, _, lengths = _validate_portions(portions, track_length_m)
    starts = np.asarray([float(p["start_m"]) for p in rows])
    ends = starts + lengths
    slow_ends = [e for p, e in zip(rows, ends)
                 if p["type"] == "Virage lent" and float(p["radius_median_m"]) < 80.0]
    medium_ends = [e for p, e in zip(rows, ends)
                   if p["type"] == "Virage moyen" and 80.0 <= float(p["radius_median_m"]) <= 250.0]
    boundaries = np.r_[starts, ends,
                       np.mod(np.asarray(slow_ends) + out_window_m, track_length_m),
                       np.mod(np.asarray(medium_ends) + relaunch_window_m, track_length_m)]
    return np.unique(np.mod(boundaries, track_length_m))
