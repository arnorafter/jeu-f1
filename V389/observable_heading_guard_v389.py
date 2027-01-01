"""V389 — require observable motion before estimating duel headings.

V387's legacy helper returned an arbitrary straight-ahead heading for a
single-sample stream. V389 adds a fail-closed public entry point without
changing V387 or any of its historical results.
"""
from __future__ import annotations

from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377
from V387.oriented_duel_envelopes_v387 import (
    OrientedDuelAuditV387,
    audit_oriented_duel_envelopes_v387,
)


def audit_observable_oriented_duel_v389(
    run: LateralMotionRunV377,
    *,
    attacker_id: str,
    defender_id: str,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
) -> OrientedDuelAuditV387:
    """Reject streams too short to establish a heading from motion."""
    for car_id in (attacker_id, defender_id):
        rows = run.samples_by_car.get(car_id, ())
        if len(rows) < 2:
            raise ValueError(
                f"V389 requires at least two position samples to infer heading: {car_id}"
            )
    return audit_oriented_duel_envelopes_v387(
        run,
        attacker_id=attacker_id,
        defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
    )


__all__ = ["audit_observable_oriented_duel_v389"]
