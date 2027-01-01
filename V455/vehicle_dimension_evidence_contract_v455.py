"""V455 — source-gated vehicle dimensions intake for four-wheel track audits.

V451 needs car-specific length, width, wheelbase and axle track width.
This module provides an auditable intake contract only: no dimensions are
estimated from ratings, photographs, generic regulations or test fixtures.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from math import isfinite
from typing import Any, Mapping

DIMENSION_FIELDS = (
    "vehicle_length_m",
    "vehicle_width_m",
    "wheelbase_m",
    "axle_track_width_m",
)


@dataclass(frozen=True)
class DimensionEvidenceV455:
    source_name: str
    source_url: str
    source_date: str
    checked_on: str
    unit: str
    car_scope: str
    reviewer: str


def validate_vehicle_dimensions_v455(
    car_id: str,
    values: Mapping[str, float],
    evidence: Mapping[str, DimensionEvidenceV455],
) -> dict[str, Any]:
    """Accept four positive SI dimensions only when each has traceable evidence."""
    if not car_id.strip():
        raise ValueError("V455 car_id must be non-empty")
    if set(values) != set(DIMENSION_FIELDS):
        raise ValueError("V455 requires exactly the four declared vehicle dimensions")
    if set(evidence) != set(DIMENSION_FIELDS):
        raise ValueError("V455 requires separate evidence for every dimension")
    normalized: dict[str, float] = {}
    for field in DIMENSION_FIELDS:
        value = values[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"V455 {field} must be numeric")
        if not isfinite(float(value)) or float(value) <= 0:
            raise ValueError(f"V455 {field} must be finite and positive")
        item = evidence[field]
        if not isinstance(item, DimensionEvidenceV455):
            raise ValueError(f"V455 {field} evidence has an invalid type")
        if not all((item.source_name.strip(), item.source_url.startswith(("https://", "http://")),
                    item.reviewer.strip(), item.car_scope.strip())):
            raise ValueError(f"V455 {field} evidence is incomplete")
        if item.unit != "m":
            raise ValueError(f"V455 {field} evidence must state SI metres")
        try:
            date.fromisoformat(item.source_date)
            date.fromisoformat(item.checked_on)
        except ValueError as exc:
            raise ValueError(f"V455 {field} evidence dates must be ISO YYYY-MM-DD") from exc
        if item.car_scope not in (car_id, "TEAM_SPECIFICATION:" + car_id):
            raise ValueError(f"V455 {field} evidence must identify this car or its team specification")
        normalized[field] = float(value)
    return {
        "car_id": car_id,
        "dimensions_m": normalized,
        "evidence": {key: vars(evidence[key]) for key in DIMENSION_FIELDS},
        "status": "SOURCE_REVIEW_REQUIRED",
        "accepted_for_runtime": False,
        "reason": "Evidence is structurally complete but requires independent human review before V451 use.",
    }


def empty_vehicle_dimension_intake_v455(car_ids: list[str]) -> dict[str, Any]:
    """Create blank records without inserting placeholder numeric dimensions."""
    if len(car_ids) != 18 or len(set(car_ids)) != 18:
        raise ValueError("V455 intake requires exactly 18 unique car identifiers")
    return {
        "version": "V455",
        "status": "WAITING_FOR_CAR_SPECIFIC_DIMENSIONS_AND_EVIDENCE",
        "required_fields": list(DIMENSION_FIELDS),
        "cars": {
            car_id: {
                "dimensions_m": {field: None for field in DIMENSION_FIELDS},
                "evidence": {field: None for field in DIMENSION_FIELDS},
                "status": "MISSING_SOURCE_DATA",
                "accepted_for_runtime": False,
            }
            for car_id in car_ids
        },
        "policy": [
            "No dimension may be inferred from ratings, lap times, photographs or synthetic tests.",
            "Every dimension requires its own traceable source, unit, date and car/team scope.",
            "No record is runtime-ready until independent review explicitly promotes it.",
            "V455 does not modify V228 and does not activate the live four-wheel rule.",
        ],
    }


def build_official_vehicle_dimension_intake_v455() -> dict[str, Any]:
    """Build the intake against the exact 18 official V228 car identifiers."""
    from V228.f1_vehicle_physical_characteristics_register_v228 import (
        build_vehicle_physical_register_v228,
    )
    register = build_vehicle_physical_register_v228()
    car_ids = [str(car["car_id"]) for car in register["cars"]]
    intake = empty_vehicle_dimension_intake_v455(car_ids)
    intake["source_register"] = "V228"
    intake["source_register_car_count"] = register["car_count"]
    intake["source_register_status"] = register["physical_calibration_status"]
    return intake


__all__ = ["DIMENSION_FIELDS", "DimensionEvidenceV455",
           "validate_vehicle_dimensions_v455", "empty_vehicle_dimension_intake_v455",
           "build_official_vehicle_dimension_intake_v455"]
