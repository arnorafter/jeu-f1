"""V450 — provenance-backed wheel geometry manifest for two-car track-limit checks.

No dimensions are supplied by this module. It validates explicit, sourced
wheelbase and axle-track values for the complete 18-car roster before they
can be passed to V393. Synthetic fixtures belong to tests only.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence


@dataclass(frozen=True)
class VehicleWheelGeometryEvidenceV450:
    car_id: str
    wheelbase_m: float
    wheel_track_m: float
    issuing_body: str
    source_file: str
    revision_date: str
    vehicle_specification: str
    licence: str
    sha256: str


@dataclass(frozen=True)
class AcceptedWheelGeometryManifestV450:
    wheelbase_m_by_car: Mapping[str, float]
    wheel_track_m_by_car: Mapping[str, float]
    evidence_by_car: Mapping[str, VehicleWheelGeometryEvidenceV450]
    roster_ids: tuple[str, ...]
    provenance: str = "SOURCE_BACKED_18_CAR_WHEEL_GEOMETRY_MANIFEST_V450"


def validate_wheel_geometry_manifest_v450(
    roster_ids: Sequence[str],
    records: Sequence[VehicleWheelGeometryEvidenceV450],
) -> AcceptedWheelGeometryManifestV450:
    """Accept only one complete, finite, positive, source-documented record per car."""
    ids = tuple(roster_ids)
    if len(ids) != 18 or len(set(ids)) != 18 or any(not isinstance(x, str) or not x.strip() for x in ids):
        raise ValueError("V450 requires exactly 18 distinct non-empty roster IDs")
    if len(records) != 18:
        raise ValueError("V450 requires exactly one wheel-geometry evidence record per car")
    by_id: dict[str, VehicleWheelGeometryEvidenceV450] = {}
    for item in records:
        if item.car_id in by_id:
            raise ValueError(f"V450 duplicate wheel-geometry record for {item.car_id}")
        if item.car_id not in ids:
            raise ValueError(f"V450 wheel-geometry record is outside the 18-car roster: {item.car_id}")
        if not all(isinstance(v, str) and v.strip() for v in (
            item.issuing_body, item.source_file, item.revision_date,
            item.vehicle_specification, item.licence,
        )):
            raise ValueError(f"V450 source provenance is incomplete for {item.car_id}")
        if len(item.sha256) != 64 or any(c not in "0123456789abcdefABCDEF" for c in item.sha256):
            raise ValueError(f"V450 source SHA-256 is invalid for {item.car_id}")
        if not all(isfinite(v) and v > 0 for v in (item.wheelbase_m, item.wheel_track_m)):
            raise ValueError(f"V450 wheelbase and axle track must be finite and positive for {item.car_id}")
        by_id[item.car_id] = item
    if set(by_id) != set(ids):
        missing = sorted(set(ids) - set(by_id))
        raise ValueError(f"V450 wheel-geometry evidence missing for: {', '.join(missing)}")
    ordered = {car_id: by_id[car_id] for car_id in ids}
    return AcceptedWheelGeometryManifestV450(
        {car_id: item.wheelbase_m for car_id, item in ordered.items()},
        {car_id: item.wheel_track_m for car_id, item in ordered.items()},
        ordered,
        ids,
    )


__all__ = [
    "VehicleWheelGeometryEvidenceV450",
    "AcceptedWheelGeometryManifestV450",
    "validate_wheel_geometry_manifest_v450",
]
