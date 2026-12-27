"""Timestamp-aware braking-control diagnostics (exploratory; not a pilot score).

Unlike the earlier probe, this module never compresses the telemetry timeline:
inactive-brake samples and timestamp gaps split events before derivatives are
calculated. It deliberately does not score peak deceleration (feature 1).
"""
from __future__ import annotations

from statistics import median
from typing import Iterable, Mapping


def analyze_braking_trace(
    samples: Iterable[Mapping[str, float]],
    *,
    brake_threshold: float = 50.0,
    max_gap_s: float = 0.75,
    min_event_samples: int = 4,
) -> dict:
    """Analyze contiguous brake-active episodes using real timestamps.

    Each sample requires t (seconds), speed_mps, and brake (0..100).
    Optional GPS x/y are preserved by callers but are not used in this
    longitudinal-only probe. No interpolation or extrapolation is performed.
    """
    rows = []
    for raw in samples:
        t = float(raw["t"])
        speed = float(raw["speed_mps"])
        brake = float(raw["brake"])
        if not all(map(lambda x: x == x and abs(x) != float("inf"), (t, speed, brake))):
            raise ValueError("telemetry values must be finite")
        if speed < 0 or not 0 <= brake <= 100:
            raise ValueError("speed must be non-negative and brake within [0,100]")
        rows.append({"t": t, "speed_mps": speed, "brake": brake})
    rows.sort(key=lambda x: x["t"])
    if any(b["t"] <= a["t"] for a, b in zip(rows, rows[1:])):
        raise ValueError("timestamps must be unique")

    events, active = [], []
    for row in rows:
        if active and row["t"] - active[-1]["t"] > max_gap_s:
            if len(active) >= min_event_samples:
                events.append(active)
            active = []
        if row["brake"] >= brake_threshold:
            active.append(row)
        elif active:
            if len(active) >= min_event_samples:
                events.append(active)
            active = []
    if len(active) >= min_event_samples:
        events.append(active)

    summaries = []
    for event in events:
        # Derivatives only across adjacent original samples inside the event.
        decels = []
        for a, b in zip(event, event[1:]):
            dt = b["t"] - a["t"]
            if 0 < dt <= max_gap_s:
                decels.append({
                    "t": (a["t"] + b["t"]) / 2,
                    "decel_mps2": -(b["speed_mps"] - a["speed_mps"]) / dt,
                })
        jerks = []
        for a, b in zip(decels, decels[1:]):
            dt = b["t"] - a["t"]
            if 0 < dt <= max_gap_s:
                jerks.append(abs((b["decel_mps2"] - a["decel_mps2"]) / dt))
        summaries.append({
            "start_s": event[0]["t"],
            "end_s": event[-1]["t"],
            "sample_count": len(event),
            "duration_s": event[-1]["t"] - event[0]["t"],
            "median_abs_jerk_mps3": median(jerks) if jerks else None,
            "jerk_interval_count": len(jerks),
            "median_brake_pct": median(x["brake"] for x in event),
        })
    return {
        "event_count": len(summaries),
        "events": summaries,
        "timeline_sample_count": len(rows),
        "method": "contiguous timestamped brake-active episodes; no timeline compression, interpolation or extrapolation",
        "status": "EXPLORATORY_NOT_VALIDATED",
    }


__all__ = ["analyze_braking_trace"]
