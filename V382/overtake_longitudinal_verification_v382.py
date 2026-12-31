"""V382 — longitudinal outcome verification for an authored V381 overtake.

Uses actual synchronized distance streams after lateral tracking. The caller
supplies the initial attacker deficit, the allowed side-by-side longitudinal
gap, and the required lead at exit. No vehicle length, track width, or sporting
threshold is inferred.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377
from V381.overtake_phase_coordinator_v381 import OvertakePhaseWindowV381, PHASE_SEQUENCE_V381


@dataclass(frozen=True)
class OvertakeLongitudinalVerificationV382:
    attacker_id: str
    defender_id: str
    initial_attacker_deficit_m: float
    maximum_side_by_side_gap_m: float
    observed_max_side_by_side_gap_m: float
    exit_attacker_lead_m: float
    required_exit_lead_m: float
    side_by_side_gap_ok: bool
    exit_lead_ok: bool
    passed: bool
    provenance: str = "MEASURED_LONGITUDINAL_OVERTAKE_OUTCOME"


def _unwrapped_progress_v382(rows, circuit_length_m: float) -> tuple[float, ...]:
    values = [rows[0].distance_m]
    for previous, current in zip(rows, rows[1:]):
        delta = (current.distance_m - previous.distance_m) % circuit_length_m
        values.append(values[-1] + delta)
    return tuple(values)


def _at_time_v382(timestamps, values, target_time: float) -> float:
    if target_time < timestamps[0] - 1e-9 or target_time > timestamps[-1] + 1e-9:
        raise ValueError("V382 phase boundary lies outside the motion run")
    if target_time <= timestamps[0]:
        return values[0]
    for index in range(1, len(timestamps)):
        if target_time <= timestamps[index]:
            span = timestamps[index] - timestamps[index - 1]
            ratio = (target_time - timestamps[index - 1]) / span
            return values[index - 1] + ratio * (values[index] - values[index - 1])
    return values[-1]


def verify_overtake_longitudinal_outcome_v382(
    run: LateralMotionRunV377,
    *,
    attacker_id: str,
    defender_id: str,
    phases: tuple[OvertakePhaseWindowV381, ...],
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
) -> OvertakeLongitudinalVerificationV382:
    """Verify that the measured pass clears caller-defined longitudinal criteria."""
    ids = set(run.samples_by_car)
    if run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS" or len(ids) != 18:
        raise ValueError("V382 requires an 18-car V377-compatible tracked run")
    if attacker_id == defender_id or attacker_id not in ids or defender_id not in ids:
        raise ValueError("V382 requires two distinct cars present in the run")
    if tuple(window.phase for window in phases) != PHASE_SEQUENCE_V381:
        raise ValueError("V382 requires the ordered V381 four-phase schedule")
    for value, label in (
        (initial_attacker_deficit_m, "initial deficit"),
        (maximum_side_by_side_gap_m, "side-by-side gap"),
        (required_exit_lead_m, "required exit lead"),
    ):
        if not isfinite(value) or value < 0:
            raise ValueError(f"V382 {label} must be finite and non-negative")
    if not isfinite(run.circuit_length_m) or run.circuit_length_m <= 0:
        raise ValueError("V382 circuit length must be finite and positive")

    ordered_ids = sorted(ids)
    reference = run.samples_by_car[ordered_ids[0]]
    if not reference:
        raise ValueError("V382 cannot verify empty streams")
    timestamps = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in timestamps) or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V382 timestamps must be finite and strictly increasing")
    for cid in ordered_ids:
        rows = run.samples_by_car[cid]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V382 requires synchronized 18-car streams")
        if any(not isfinite(row.distance_m) for row in rows):
            raise ValueError("V382 distances must be finite")

    for index, window in enumerate(phases):
        if not isfinite(window.start_time_s) or not isfinite(window.end_time_s) or window.end_time_s <= window.start_time_s:
            raise ValueError("V382 phase windows must have finite positive duration")
        if index and abs(phases[index - 1].end_time_s - window.start_time_s) > 1e-9:
            raise ValueError("V382 phase windows must be contiguous")
    if abs(phases[0].start_time_s - timestamps[0]) > 1e-9 or abs(phases[-1].end_time_s - timestamps[-1]) > 1e-9:
        raise ValueError("V382 phases must cover the complete motion run")

    attacker_progress = _unwrapped_progress_v382(run.samples_by_car[attacker_id], run.circuit_length_m)
    defender_progress = _unwrapped_progress_v382(run.samples_by_car[defender_id], run.circuit_length_m)
    relative = tuple(
        -initial_attacker_deficit_m + (a - attacker_progress[0]) - (d - defender_progress[0])
        for a, d in zip(attacker_progress, defender_progress)
    )
    side_window = phases[1]
    side_gaps = [
        abs(relative[i]) for i, timestamp in enumerate(timestamps)
        if side_window.start_time_s - 1e-9 <= timestamp <= side_window.end_time_s + 1e-9
    ]
    if not side_gaps:
        side_gaps = [
            abs(_at_time_v382(timestamps, relative, side_window.start_time_s)),
            abs(_at_time_v382(timestamps, relative, side_window.end_time_s)),
        ]
    observed_gap = max(side_gaps)
    exit_lead = _at_time_v382(timestamps, relative, phases[2].end_time_s)
    gap_ok = observed_gap <= maximum_side_by_side_gap_m + 1e-9
    lead_ok = exit_lead >= required_exit_lead_m - 1e-9
    return OvertakeLongitudinalVerificationV382(
        attacker_id, defender_id, initial_attacker_deficit_m,
        maximum_side_by_side_gap_m, observed_gap, exit_lead,
        required_exit_lead_m, gap_ok, lead_ok, gap_ok and lead_ok,
    )


__all__ = ["OvertakeLongitudinalVerificationV382", "verify_overtake_longitudinal_outcome_v382"]
