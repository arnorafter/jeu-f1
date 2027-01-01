"""V413 — fail-closed acceptance gate for sampled plus swept duel geometry."""
from dataclasses import dataclass

from V393.track_frame_duel_geometry_v393 import DuelGeometryAuditV393
from V404.swept_rectangles_v404 import SweptRectAuditV404, audit_swept_rectangles_v404


@dataclass(frozen=True)
class ContinuousDuelAcceptanceV413:
    sampled_contact_free: bool
    swept_fully_certified_clear: bool
    midpoint_overlap_detected: bool
    accepted: bool
    swept_audit: SweptRectAuditV404
    provenance: str = "V413_FAIL_CLOSED_SAMPLED_AND_SWEPT_RECTANGLE_GATE"


def audit_continuous_duel_acceptance_v413(
    sampled: DuelGeometryAuditV393,
    *,
    vehicle_length_m_by_car: dict[str, float],
    vehicle_width_m_by_car: dict[str, float],
    sampled_candidate_accepted: bool,
    max_subdivisions: int = 64,
) -> ContinuousDuelAcceptanceV413:
    """Never promote a sampled-only pass when any swept interval is unresolved."""
    swept = audit_swept_rectangles_v404(
        sampled,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
        max_subdivisions=max_subdivisions,
    )
    sampled_clear = sampled.overlap_count == 0
    swept_clear = (
        swept.unresolved_interval_count == 0
        and swept.certified_clear_interval_count == len(swept.intervals)
    )
    midpoint_overlap = any(row.midpoint_overlap_detected for row in swept.intervals)
    return ContinuousDuelAcceptanceV413(
        sampled_contact_free=sampled_clear,
        swept_fully_certified_clear=swept_clear,
        midpoint_overlap_detected=midpoint_overlap,
        accepted=bool(sampled_candidate_accepted and sampled_clear and swept_clear),
        swept_audit=swept,
    )


__all__ = ["ContinuousDuelAcceptanceV413", "audit_continuous_duel_acceptance_v413"]
