"""V454 — common geometry baseline approved for all 18 game cars.

The game uses one shared 2024-style reference monoplace geometry for every
car. No historical per-driver or per-team lookup is performed.
"""
from __future__ import annotations

from typing import Sequence

from V450.vehicle_wheel_geometry_manifest_v450 import VehicleWheelGeometryEvidenceV450

WHEELBASE_M = 3.6
WHEEL_TRACK_M = 2.0
BASELINE_SHA256 = "041355511bd7476ba152e454b4e30c9178d7d56adf00c21ff510c8228a131d50"


def build_standard_2024_gameplay_wheel_records_v454(
    roster_ids: Sequence[str],
) -> tuple[VehicleWheelGeometryEvidenceV450, ...]:
    """Apply the same approved geometry reference to all 18 game cars."""
    ids = tuple(roster_ids)
    if len(ids) != 18 or len(set(ids)) != 18 or any(
        not isinstance(car_id, str) or not car_id.strip() for car_id in ids
    ):
        raise ValueError("V454 requires exactly 18 distinct non-empty car IDs")
    return tuple(
        VehicleWheelGeometryEvidenceV450(
            car_id=car_id,
            wheelbase_m=WHEELBASE_M,
            wheel_track_m=WHEEL_TRACK_M,
            issuing_body="Game designer approval",
            source_file="V454_STANDARDIZED_GAMEPLAY_BASELINE",
            revision_date="2027-01-02",
            vehicle_specification="Common 2024-style reference monoplace for the game",
            licence="Internal game design",
            sha256=BASELINE_SHA256,
        )
        for car_id in ids
    )


__all__ = [
    "WHEELBASE_M",
    "WHEEL_TRACK_M",
    "build_standard_2024_gameplay_wheel_records_v454",
]
