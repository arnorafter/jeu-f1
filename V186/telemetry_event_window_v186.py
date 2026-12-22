"""V186 interval-centred telemetry windows recovered from the V177/V178 specification.

The local OLS slope is an explicit reconstruction candidate; the surviving
README specifies the window and validity gates but not the exact derivative
implementation. It is not labelled as the missing historical generator.
"""
from __future__ import annotations
from typing import Iterable
import numpy as np


def interval_centered_signals(timestamp_s: Iterable[float],
                              speed_kmh: Iterable[float],
                              brake: Iterable[float],
                              half_window_s: float = 0.5,
                              min_span_s: float = 0.75,
                              max_span_s: float = 1.25,
                              max_internal_gap_s: float = 0.75,
                              brake_majority: float = 0.5) -> dict[str, np.ndarray]:
    """Build one centred ~1s evidence window per adjacent car_data interval."""
    t = np.asarray(list(timestamp_s), dtype=float)
    speed = np.asarray(list(speed_kmh), dtype=float)
    brake_values = np.asarray(list(brake), dtype=float)
    if len(t) < 3 or len(t) != len(speed) or len(t) != len(brake_values):
        raise ValueError("timestamps, speed and brake must have equal length >=3")
    if not all(np.isfinite(x).all() for x in (t, speed, brake_values)):
        raise ValueError("telemetry arrays must be finite")
    if np.any(np.diff(t) <= 0):
        raise ValueError("timestamps must be strictly increasing")
    if np.any(speed < 0) or np.any((brake_values < 0) | (brake_values > 1)):
        raise ValueError("speed must be non-negative and brake must be in [0, 1]")
    if half_window_s <= 0 or min_span_s <= 0 or max_span_s < min_span_s:
        raise ValueError("invalid window configuration")
    if not 0 < brake_majority <= 1:
        raise ValueError("brake_majority must be in (0, 1]")

    centers = (t[:-1] + t[1:]) / 2.0
    acceleration = np.full(len(centers), np.nan)
    brake_active = np.zeros(len(centers), dtype=bool)
    valid = np.zeros(len(centers), dtype=bool)
    sample_count = np.zeros(len(centers), dtype=int)
    for i, center in enumerate(centers):
        ids = np.flatnonzero((t >= center-half_window_s) & (t <= center+half_window_s))
        sample_count[i] = len(ids)
        if len(ids) < 2:
            continue
        span = float(t[ids[-1]] - t[ids[0]])
        gaps = np.diff(t[ids])
        if not min_span_s <= span <= max_span_s or np.any(gaps > max_internal_gap_s):
            continue
        valid[i] = True
        brake_active[i] = float(np.mean(brake_values[ids] > 0)) >= brake_majority
        acceleration[i] = float(np.polyfit(t[ids], speed[ids] / 3.6, 1)[0])

    return {
        "interval_center_s": centers,
        "acceleration_mps2": acceleration,
        "brake_active": brake_active,
        "window_valid": valid,
        "window_sample_count": sample_count,
    }
