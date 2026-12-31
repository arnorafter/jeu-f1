"""V376 — deterministic, source-backed overtaking scenario harness.

This layer exercises V374 decisions against V375 geometry for Imola and
Hockenheim. It does not create vehicle motion, longitudinal overlap, or track
limits. Engagement is an explicit scenario input, not inferred here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from simple_inside_outside_v374 import (
    DuelSideEvidenceV374, DuelSideDecisionV374, TurnDirectionV374,
    classify_duel_sides_v374,
)
from track_geometry_v375 import TrackGeometryV375, TurnDirectionV375
from full_calendar_track_catalogue_v375 import FullCalendarTrackV375


@dataclass(frozen=True)
class OvertakeScenarioV376:
    circuit: str
    distance_m: float
    turn_direction: TurnDirectionV374
    attacker_offset_m: float
    defender_offset_m: float
    engagement_confirmed: bool
    source_widths_available: bool
    decision: DuelSideDecisionV374


def find_corner_sample_v376(
    geometry: TrackGeometryV375, *, samples: int = 1200,
    lookahead_m: float = 12.0,
) -> tuple[float, TurnDirectionV374]:
    """Find a reproducible non-straight sample from the real centreline."""
    if samples < 20:
        raise ValueError("V376 corner search requires at least 20 samples")
    for index in range(samples):
        distance = geometry.circuit_length_m * index / samples
        direction = geometry.turn_direction_at(distance, lookahead_m=lookahead_m)
        if direction == TurnDirectionV375.LEFT:
            return distance, TurnDirectionV374.LEFT
        if direction == TurnDirectionV375.RIGHT:
            return distance, TurnDirectionV374.RIGHT
    raise ValueError(f"V376 found no classifiable corner on {geometry.circuit}")


def find_corner_samples_by_direction_v376(
    geometry: TrackGeometryV375, *, samples: int = 1200,
    lookahead_m: float = 12.0,
) -> dict[TurnDirectionV374, float]:
    """Find one real centreline sample for each available turn direction."""
    if samples < 20:
        raise ValueError("V376 corner search requires at least 20 samples")
    found: dict[TurnDirectionV374, float] = {}
    for index in range(samples):
        distance = geometry.circuit_length_m * index / samples
        direction = geometry.turn_direction_at(distance, lookahead_m=lookahead_m)
        if direction == TurnDirectionV375.LEFT:
            found.setdefault(TurnDirectionV374.LEFT, distance)
        elif direction == TurnDirectionV375.RIGHT:
            found.setdefault(TurnDirectionV374.RIGHT, distance)
        if len(found) == 2:
            break
    return found


def run_inside_overtake_scenario_v376(
    track: FullCalendarTrackV376, *, engagement_confirmed: bool = True,
    lateral_separation_m: float = 2.0,
) -> OvertakeScenarioV376:
    """Place attacker inside and defender outside using signed offsets.

    This is a rule-contract scenario, not a physical collision/space simulation.
    """
    if lateral_separation_m <= 0:
        raise ValueError("V376 lateral separation must be positive")
    distance, turn = find_corner_sample_v376(track.geometry)
    inside_offset = lateral_separation_m if turn == TurnDirectionV374.RIGHT else -lateral_separation_m
    evidence = DuelSideEvidenceV374(
        attacker_lateral_offset_m=inside_offset,
        defender_lateral_offset_m=-inside_offset,
        turn_direction=turn,
        attacker_significantly_alongside_before_apex=engagement_confirmed,
    )
    decision = classify_duel_sides_v374(evidence)
    return OvertakeScenarioV376(
        circuit=track.official_gp,
        distance_m=distance,
        turn_direction=turn,
        attacker_offset_m=inside_offset,
        defender_offset_m=-inside_offset,
        engagement_confirmed=engagement_confirmed,
        source_widths_available=track.widths_available,
        decision=decision,
    )


def run_selected_overtake_scenarios_v376(
    tracks: Mapping[str, FullCalendarTrackV376],
) -> dict[str, OvertakeScenarioV376]:
    """Run only the two explicitly selected, source-backed circuits."""
    required = ("Imola", "Hockenheim")
    missing = [name for name in required if name not in tracks]
    if missing:
        raise ValueError(f"V376 missing selected source tracks: {', '.join(missing)}")
    return {
        name: run_inside_overtake_scenario_v376(tracks[name])
        for name in required
    }


__all__ = [
    "OvertakeScenarioV376", "find_corner_sample_v376",
    "find_corner_samples_by_direction_v376",
    "run_inside_overtake_scenario_v376",
    "run_selected_overtake_scenarios_v376",
]
