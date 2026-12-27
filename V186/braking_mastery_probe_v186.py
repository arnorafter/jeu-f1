"""Experimental brake-control probe; diagnostic only, not wired to race timing.

It measures pedal-input shape inside an already identified braking event.
Peak pressure and vehicle deceleration are deliberately not scored here:
those belong to braking performance (feature 1), not braking mastery.
No lap-time coefficient or pilot rating is produced by this module.
"""
from __future__ import annotations

import math
from typing import Iterable


def measure_braking_control(brake_pct: Iterable[float]) -> dict[str, float]:
    """Return pedal oscillation and release monotonicity for one brake event.

    Input must be an ordered event trace, sampled at the native timestamps
    supplied by the caller. This first probe accepts values only; production
    use must pass timestamp-aware, gap-validated event samples.
    """
    values = [float(value) for value in brake_pct]
    if len(values) < 5:
        raise ValueError("at least five brake samples are required")
    if any(not math.isfinite(value) or value < 0 or value > 100 for value in values):
        raise ValueError("brake_pct values must be finite and within [0, 100]")
    peak = max(values)
    if peak <= 0:
        raise ValueError("braking event must contain positive brake pressure")
    peak_index = values.index(peak)
    if peak_index == 0 or peak_index == len(values) - 1:
        raise ValueError("braking event must include samples before and after peak")

    total_variation = sum(abs(b - a) for a, b in zip(values, values[1:]))
    expected_monotonic_variation = 2.0 * (max(values) - min(values))
    oscillation_excess = max(0.0, total_variation - expected_monotonic_variation)
    oscillation_index = (
        oscillation_excess / expected_monotonic_variation
        if expected_monotonic_variation > 0 else 0.0
    )

    release = values[peak_index:]
    release_steps = [b - a for a, b in zip(release, release[1:])]
    release_monotonicity = (
        sum(step <= 0 for step in release_steps) / len(release_steps)
        if release_steps else 0.0
    )
    return {
        "peak_brake_pct": peak,
        "pedal_oscillation_index": oscillation_index,
        "release_monotonicity": release_monotonicity,
        "sample_count": float(len(values)),
    }


__all__ = ["measure_braking_control"]
