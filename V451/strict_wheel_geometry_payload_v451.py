from __future__ import annotations

from math import isfinite
from typing import Sequence

from V450.vehicle_wheel_geometry_manifest_v450 import AcceptedWheelGeometryManifestV450, VehicleWheelGeometryEvidenceV450, validate_wheel_geometry_manifest_v450


def validate_wheel_geometry_payload_v451(roster_ids: Sequence[str], records: Sequence[VehicleWheelGeometryEvidenceV450]) -> AcceptedWheelGeometryManifestV450:
    """Reject malformed runtime types before delegating unchanged V450 rules."""
    if isinstance(roster_ids, (str, bytes)) or not isinstance(roster_ids, Sequence):
        raise ValueError("V451 roster_ids must be a sequence of 18 strings")
    if any(not isinstance(car_id, str) or not car_id.strip() for car_id in roster_ids):
        raise ValueError("V451 roster IDs must be non-empty strings")
    if isinstance(records, (str, bytes)) or not isinstance(records, Sequence):
        raise ValueError("V451 records must be a sequence of evidence records")
    for index, item in enumerate(records):
        if not isinstance(item, VehicleWheelGeometryEvidenceV450):
            raise ValueError(f"V451 record {index} has an unsupported record type")
        for field_name in ("wheelbase_m", "wheel_track_m"):
            value = getattr(item, field_name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"V451 {field_name} must be a numeric value")
            if not isfinite(value):
                raise ValueError(f"V451 {field_name} must be finite")
        if not isinstance(item.car_id, str):
            raise ValueError(f"V451 record {index} car_id must be a string")
    return validate_wheel_geometry_manifest_v450(roster_ids, records)


__all__ = ["validate_wheel_geometry_payload_v451"]
