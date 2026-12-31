"""V371 — explicit corner-space duty, without an automatic position concession.

The approved sporting principle is narrow: when an inside attacker is
significantly alongside before the apex, the outside driver must leave usable
racing space. Leaving that space does not require the outside driver to yield
the position. This contract deliberately does not define a numeric overlap
threshold or decide incident fault; both require separately validated rules.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CornerSpaceStatusV371(str, Enum):
    SPACE_REQUIRED = "SPACE_REQUIRED"
    NO_SPECIAL_SPACE_DUTY_ESTABLISHED = "NO_SPECIAL_SPACE_DUTY_ESTABLISHED"


@dataclass(frozen=True)
class CornerEngagementEvidenceV371:
    """Evidence classification supplied by the race observation layer."""

    inside_attacker_significantly_alongside_before_apex: bool


@dataclass(frozen=True)
class CornerSpaceDecisionV371:
    status: CornerSpaceStatusV371
    outside_driver_must_leave_space: bool
    outside_driver_must_concede_position: bool
    both_drivers_may_continue_side_by_side: bool
    fault_determined: bool


def decide_corner_space_duty_v371(
    evidence: CornerEngagementEvidenceV371,
) -> CornerSpaceDecisionV371:
    """Apply the approved space duty without treating it as a pass order.

    The function consumes an already-classified engagement fact. It does not
    infer overlap from coordinates, invent a threshold, or assign fault.
    """
    if not isinstance(evidence, CornerEngagementEvidenceV371):
        raise TypeError("V371 requires CornerEngagementEvidenceV371")
    engaged = evidence.inside_attacker_significantly_alongside_before_apex
    if not isinstance(engaged, bool):
        raise TypeError("V371 engagement evidence must be boolean")

    return CornerSpaceDecisionV371(
        status=(
            CornerSpaceStatusV371.SPACE_REQUIRED
            if engaged
            else CornerSpaceStatusV371.NO_SPECIAL_SPACE_DUTY_ESTABLISHED
        ),
        outside_driver_must_leave_space=engaged,
        outside_driver_must_concede_position=False,
        both_drivers_may_continue_side_by_side=engaged,
        fault_determined=False,
    )


__all__ = [
    "CornerSpaceStatusV371",
    "CornerEngagementEvidenceV371",
    "CornerSpaceDecisionV371",
    "decide_corner_space_duty_v371",
]
