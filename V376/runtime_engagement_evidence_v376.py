"""V376 — derive pre-apex side-by-side evidence from synchronized telemetry.

No engagement threshold is hard-coded: the caller must supply the permitted
longitudinal separation. Missing signed offsets or missing synchronized samples
produce no evidence rather than a guessed value.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Iterable

from simple_inside_outside_v374 import (
    DuelSideEvidenceV374, DuelSideDecisionV374, TurnDirectionV374,
    classify_duel_sides_v374,
)
from f1_intralap_window_detector_v92 import TelemetrySampleV92


@dataclass(frozen=True)
class RuntimeEngagementV376:
    evidence: DuelSideEvidenceV374
    observation_timestamp_s: float
    longitudinal_gap_m: float
    apex_crossing_time_attacker_s: float
    apex_crossing_time_defender_s: float


def _apex_crossing_time_v376(
    rows: list[TelemetrySampleV92], apex_distance_m: float,
    max_sample_gap_s: float,
) -> float | None:
    ordered = sorted(rows, key=lambda row: row.timestamp_s)
    for first, second in zip(ordered, ordered[1:]):
        dt = second.timestamp_s - first.timestamp_s
        if (0 < dt <= max_sample_gap_s
                and first.distance_m <= apex_distance_m <= second.distance_m
                and second.distance_m > first.distance_m):
            ratio = (apex_distance_m - first.distance_m) / (
                second.distance_m - first.distance_m
            )
            return first.timestamp_s + ratio * dt
    return None


def derive_pre_apex_engagement_v376(
    samples: Iterable[TelemetrySampleV92], *,
    attacker_car_id: str,
    defender_car_id: str,
    circuit_length_m: float,
    apex_distance_m: float,
    turn_direction: TurnDirectionV374,
    max_longitudinal_gap_m: float,
    max_sample_gap_s: float = 0.75,
) -> RuntimeEngagementV376 | None:
    """Derive V374 engagement from a shared timestamp before both apex crossings.

    Returns None if either apex crossing cannot be interpolated, no common
    pre-apex timestamp exists, or signed lateral telemetry is unavailable.
    The supplied gap threshold is a scenario/game rule input and is never
    silently replaced with a guessed car-length constant.
    """
    if not attacker_car_id or not defender_car_id or attacker_car_id == defender_car_id:
        raise ValueError("V376 requires two distinct non-empty car IDs")
    values = (circuit_length_m, apex_distance_m, max_longitudinal_gap_m, max_sample_gap_s)
    if not all(isfinite(float(value)) for value in values):
        raise ValueError("V376 engagement limits must be finite")
    if circuit_length_m <= 0 or not 0 <= apex_distance_m < circuit_length_m:
        raise ValueError("V376 circuit length or apex distance is invalid")
    if max_longitudinal_gap_m < 0 or max_sample_gap_s <= 0:
        raise ValueError("V376 engagement thresholds are invalid")
    if turn_direction not in (TurnDirectionV374.LEFT, TurnDirectionV374.RIGHT):
        raise ValueError("V376 engagement requires a left or right turn")

    by_car: dict[str, list[TelemetrySampleV92]] = {
        attacker_car_id: [], defender_car_id: [],
    }
    for sample in samples:
        sample.validate()
        if sample.car_id in by_car:
            by_car[sample.car_id].append(sample)
    if not by_car[attacker_car_id] or not by_car[defender_car_id]:
        return None

    attacker_crossing = _apex_crossing_time_v376(
        by_car[attacker_car_id], apex_distance_m, max_sample_gap_s
    )
    defender_crossing = _apex_crossing_time_v376(
        by_car[defender_car_id], apex_distance_m, max_sample_gap_s
    )
    if attacker_crossing is None or defender_crossing is None:
        return None

    attacker_by_time = {row.timestamp_s: row for row in by_car[attacker_car_id]}
    defender_by_time = {row.timestamp_s: row for row in by_car[defender_car_id]}
    common_times = sorted(
        set(attacker_by_time) & set(defender_by_time),
        reverse=True,
    )
    observation = None
    for timestamp in common_times:
        if timestamp >= min(attacker_crossing, defender_crossing):
            continue
        a = attacker_by_time[timestamp]
        d = defender_by_time[timestamp]
        # Both samples must belong to the same current lap as their own
        # interpolated apex crossing, not a stale previous-lap observation.
        if a.lap != max(row.lap for row in by_car[attacker_car_id]
                        if row.timestamp_s <= attacker_crossing):
            continue
        if d.lap != max(row.lap for row in by_car[defender_car_id]
                        if row.timestamp_s <= defender_crossing):
            continue
        if a.distance_m > apex_distance_m or d.distance_m > apex_distance_m:
            continue
        if a.lateral_offset_m is None or d.lateral_offset_m is None:
            continue
        observation = (timestamp, a, d)
        break
    if observation is None:
        return None

    timestamp, attacker, defender = observation
    attacker_progress = (attacker.lap - 1) * circuit_length_m + attacker.distance_m
    defender_progress = (defender.lap - 1) * circuit_length_m + defender.distance_m
    gap = abs(attacker_progress - defender_progress)
    evidence = DuelSideEvidenceV374(
        attacker_lateral_offset_m=attacker.lateral_offset_m,
        defender_lateral_offset_m=defender.lateral_offset_m,
        turn_direction=turn_direction,
        attacker_significantly_alongside_before_apex=gap <= max_longitudinal_gap_m,
    )
    return RuntimeEngagementV376(
        evidence=evidence,
        observation_timestamp_s=timestamp,
        longitudinal_gap_m=gap,
        apex_crossing_time_attacker_s=attacker_crossing,
        apex_crossing_time_defender_s=defender_crossing,
    )


def classify_runtime_engagement_v376(
    samples: Iterable[TelemetrySampleV92], **kwargs,
) -> tuple[RuntimeEngagementV376, DuelSideDecisionV374] | None:
    """Feed measured pre-apex evidence into the frozen V374 decision rule."""
    engagement = derive_pre_apex_engagement_v376(samples, **kwargs)
    if engagement is None:
        return None
    return engagement, classify_duel_sides_v374(engagement.evidence)


__all__ = [
    "RuntimeEngagementV376", "derive_pre_apex_engagement_v376",
    "classify_runtime_engagement_v376",
]
