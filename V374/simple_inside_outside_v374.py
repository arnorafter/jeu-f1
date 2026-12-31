"""V374 — simple inside/outside classification for an existing duel.

Signed lateral offsets are measured relative to the circuit centreline and in
the direction of travel: positive is right, negative is left. Turn direction
determines which side is the inside. This module does not invent telemetry or
decide whether longitudinal overlap is significant; that engagement fact must
come from a valid runtime observation.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from enum import Enum


class TurnDirectionV374(str, Enum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"


class TrackSideV374(str, Enum):
    INSIDE = "INSIDE"
    OUTSIDE = "OUTSIDE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class DuelSideEvidenceV374:
    attacker_lateral_offset_m: float
    defender_lateral_offset_m: float
    turn_direction: TurnDirectionV374
    attacker_significantly_alongside_before_apex: bool


@dataclass(frozen=True)
class DuelSideDecisionV374:
    attacker_side: TrackSideV374
    defender_side: TrackSideV374
    outside_driver_must_leave_space: bool
    outside_driver_must_concede_position: bool
    both_drivers_may_continue_side_by_side: bool
    reason: str


def _side(offset: float, inside_sign: int) -> TrackSideV374:
    if offset == 0:
        return TrackSideV374.UNKNOWN
    return TrackSideV374.INSIDE if (offset > 0) == (inside_sign > 0) else TrackSideV374.OUTSIDE


def classify_duel_sides_v374(evidence: DuelSideEvidenceV374) -> DuelSideDecisionV374:
    """Classify sides and apply the approved space duty without yielding position."""
    if not isinstance(evidence, DuelSideEvidenceV374):
        raise TypeError("V374 requires DuelSideEvidenceV374")
    if evidence.turn_direction not in (TurnDirectionV374.LEFT, TurnDirectionV374.RIGHT):
        raise ValueError("V374 requires a LEFT or RIGHT turn")
    for value in (evidence.attacker_lateral_offset_m, evidence.defender_lateral_offset_m):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("V374 lateral offsets must be numeric")
        if not isfinite(float(value)):
            raise ValueError("V374 lateral offsets must be finite")
    if not isinstance(evidence.attacker_significantly_alongside_before_apex, bool):
        raise TypeError("V374 engagement evidence must be boolean")

    # Positive lateral offset is to the right of the direction of travel.
    inside_sign = -1 if evidence.turn_direction == TurnDirectionV374.LEFT else 1
    attacker_side = _side(evidence.attacker_lateral_offset_m, inside_sign)
    defender_side = _side(evidence.defender_lateral_offset_m, inside_sign)
    distinct_sides = {attacker_side, defender_side} == {
        TrackSideV374.INSIDE, TrackSideV374.OUTSIDE
    }
    engaged_inside = (
        distinct_sides
        and attacker_side == TrackSideV374.INSIDE
        and evidence.attacker_significantly_alongside_before_apex
    )
    return DuelSideDecisionV374(
        attacker_side=attacker_side,
        defender_side=defender_side,
        outside_driver_must_leave_space=engaged_inside,
        outside_driver_must_concede_position=False,
        both_drivers_may_continue_side_by_side=engaged_inside,
        reason=(
            "INSIDE_ATTACKER_ENGAGED_SPACE_REQUIRED"
            if engaged_inside
            else "NO_INSIDE_ENGAGEMENT_DUTY_ESTABLISHED"
        ),
    )


__all__ = [
    "TurnDirectionV374",
    "TrackSideV374",
    "DuelSideEvidenceV374",
    "DuelSideDecisionV374",
    "classify_duel_sides_v374",
]
