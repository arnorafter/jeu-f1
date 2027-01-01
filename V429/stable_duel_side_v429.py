"""V429 — fail-closed stability guard for inside/outside classification.

V393 reports a per-frame inside/outside label. This adapter refuses to treat
those labels as one continuous duel-side classification if the turn direction
or inside car changes during the longitudinal-overlap phase. It does not alter
V393 geometry, contact detection, right-of-way, or any sporting rule.
"""
from dataclasses import dataclass

from V393.track_frame_duel_geometry_v393 import DuelGeometryAuditV393


@dataclass(frozen=True)
class StableDuelSideV429:
    accepted: bool
    inside_car_id: str | None
    outside_car_id: str | None
    checked_overlap_frames: int
    reason: str


def audit_stable_duel_side_v429(audit: DuelGeometryAuditV393) -> StableDuelSideV429:
    """Accept a single inside/outside assignment only if stable across overlap."""
    frames = tuple(frame for frame in audit.frames if frame.longitudinal_overlap)
    if not frames:
        return StableDuelSideV429(False, None, None, 0, "NO_LONGITUDINAL_OVERLAP")
    directions = {frame.turn_direction for frame in frames}
    inside_ids = {frame.inside_car_id for frame in frames}
    if "straight_or_unresolved" in directions or len(directions) != 1:
        return StableDuelSideV429(
            False, None, None, len(frames), "TURN_DIRECTION_NOT_STABLE_DURING_OVERLAP"
        )
    if None in inside_ids or len(inside_ids) != 1:
        return StableDuelSideV429(
            False, None, None, len(frames), "INSIDE_CAR_NOT_STABLE_DURING_OVERLAP"
        )
    inside = next(iter(inside_ids))
    outside = audit.defender_id if inside == audit.attacker_id else audit.attacker_id
    return StableDuelSideV429(
        True, inside, outside, len(frames), "STABLE_ACROSS_ALL_OVERLAP_FRAMES"
    )


__all__ = ["StableDuelSideV429", "audit_stable_duel_side_v429"]
