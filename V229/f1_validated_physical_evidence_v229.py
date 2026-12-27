"""V229 — evidence-gated ingestion of physical data into the V228 register.

Only approved, car-specific, unit-labelled and traceable evidence is accepted.
This module validates data; it does not estimate or manufacture car physics.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date
from urllib.parse import urlsplit
from math import isfinite
from typing import Any, Mapping, Sequence

from V228.f1_vehicle_physical_characteristics_register_v228 import (
    ALL_PHYSICAL_FIELDS, FORCE_FIELDS, MOTION_FIELDS,
    build_vehicle_physical_register_v228,
)

UNITS = {
    "max_accel_mps2": "m/s^2",
    "max_brake_mps2": "m/s^2",
    "max_speed_kmh": "km/h",
    "response_s": "s",
    "wheel_torque_nm": "N*m",
    "engine_power_w": "W",
    "gear_ratio": "ratio",
    "effective_wheel_radius_m": "m",
    "tyre_friction_coefficient": "1",
    "normal_load_n": "N",
    "brake_force_n": "N",
    "dry_vehicle_mass_kg": "kg",
    "aerodynamic_drag_area_m2": "m^2",
}
BOUNDS = {
    "max_accel_mps2": (0.1, 30.0),
    "max_brake_mps2": (0.1, 60.0),
    "max_speed_kmh": (100.0, 500.0),
    "response_s": (0.01, 5.0),
    "wheel_torque_nm": (1.0, 5000.0),
    "engine_power_w": (1000.0, 2_000_000.0),
    "gear_ratio": (0.1, 30.0),
    "effective_wheel_radius_m": (0.1, 1.0),
    "tyre_friction_coefficient": (0.1, 5.0),
    "normal_load_n": (100.0, 100_000.0),
    "brake_force_n": (100.0, 100_000.0),
    "dry_vehicle_mass_kg": (100.0, 2000.0),
    "aerodynamic_drag_area_m2": (0.1, 10.0),
}
APPROVED_SOURCE_KINDS = {
    "manufacturer_specification",
    "fia_technical_document",
    "official_team_technical_document",
    "approved_historical_archive",
}


def _validate_evidence_row(row: Mapping[str, Any], known_ids: set[str]) -> None:
    required = {"car_id", "field", "value", "unit", "source_kind",
                "source_reference", "source_date", "approval_status"}
    if not isinstance(row, Mapping) or set(row) != required:
        raise ValueError("V229 evidence row must contain exactly the required fields")
    car_id = row["car_id"]
    if not isinstance(car_id, str) or not car_id.strip():
        raise ValueError("V229 car_id must be a non-empty scalar string")
    if car_id not in known_ids:
        raise ValueError(f"V229 unknown official car: {car_id!r}")
    field = row["field"]
    if not isinstance(field, str) or field not in ALL_PHYSICAL_FIELDS:
        raise ValueError(f"V229 unsupported physical field: {field!r}")
    if row["unit"] != UNITS[field]:
        raise ValueError(f"V229 wrong unit for {field}; expected {UNITS[field]}")
    value = row["value"]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(float(value)):
        raise ValueError(f"V229 {field} must be a finite numeric value")
    low, high = BOUNDS[field]
    if not low <= float(value) <= high:
        raise ValueError(f"V229 {field} outside conservative intake bounds [{low}, {high}]")
    source_kind = row["source_kind"]
    if not isinstance(source_kind, str) or source_kind not in APPROVED_SOURCE_KINDS:
        raise ValueError("V229 source kind is not an approved technical evidence category")
    reference = row["source_reference"]
    if not isinstance(reference, str) or not reference.strip():
        raise ValueError("V229 source reference is required")
    reference = reference.strip()
    if reference.casefold() in {"tbd", "unknown", "placeholder", "test", "n/a"}:
        raise ValueError("V229 source reference cannot be a placeholder")
    if "://" in reference:
        parsed = urlsplit(reference)
        host = (parsed.hostname or "").casefold()
        reserved_hosts = {"example.com", "example.org", "example.net", "example.invalid", "localhost"}
        if (parsed.scheme not in {"http", "https"} or not host
                or host in reserved_hosts or host.endswith(".example")
                or host.endswith(".invalid")):
            raise ValueError("V229 source URL must identify a non-placeholder HTTP(S) source")
    source_date = row["source_date"]
    if not isinstance(source_date, str):
        raise ValueError("V229 source date must use a real YYYY-MM-DD calendar date")
    try:
        parsed_date = date.fromisoformat(source_date)
    except ValueError:
        raise ValueError("V229 source date must use a real YYYY-MM-DD calendar date") from None
    if parsed_date.isoformat() != source_date:
        raise ValueError("V229 source date must use canonical YYYY-MM-DD format")
    if row["approval_status"] != "approved":
        raise ValueError("V229 physical values require explicit approved status")


def ingest_approved_physical_evidence_v229(
    evidence_rows: Sequence[Mapping[str, Any]],
    register: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Return a copied register enriched only by approved car-specific evidence."""
    result = deepcopy(dict(register) if register is not None
                       else build_vehicle_physical_register_v228())
    cars = result.get("cars")
    if not isinstance(cars, list) or len(cars) != 18:
        raise ValueError("V229 requires the official 18-car V228 register")
    by_id = {car.get("car_id"): car for car in cars}
    if len(by_id) != 18 or None in by_id:
        raise ValueError("V229 register must contain 18 unique car IDs")
    seen: set[tuple[str, str]] = set()
    for row in evidence_rows:
        _validate_evidence_row(row, set(by_id))
        key = (row["car_id"], row["field"])
        if key in seen:
            raise ValueError(f"V229 duplicate evidence for {key[0]} / {key[1]}")
        seen.add(key)
        car = by_id[row["car_id"]]
        if car["physical_characteristics"].get(row["field"]) is not None:
            raise ValueError(f"V229 refuses to overwrite an existing value: {key}")
        car["physical_characteristics"][row["field"]] = float(row["value"])
        car["evidence"][row["field"]] = {
            "unit": row["unit"],
            "source_kind": row["source_kind"],
            "source_reference": row["source_reference"],
            "source_date": row["source_date"],
            "approval_status": row["approval_status"],
        }

    for car in cars:
        values = car["physical_characteristics"]
        car["missing_physical_fields"] = [
            field for field in ALL_PHYSICAL_FIELDS if values.get(field) is None
        ]
        motion_ready = all(values.get(field) is not None for field in MOTION_FIELDS)
        force_ready = all(values.get(field) is not None for field in FORCE_FIELDS)
        car["motion_readiness"] = "READY_FOR_SEPARATE_REVIEW" if motion_ready else "NOT_READY"
        car["force_readiness"] = "READY_FOR_SEPARATE_REVIEW" if force_ready else "NOT_READY"
        car["status"] = ("ALL_PHYSICAL_INPUTS_PRESENT_REQUIRES_INTEGRATION_REVIEW"
                         if motion_ready and force_ready else "PARTIAL_OR_MISSING_PHYSICAL_DATA")

    result["version"] = "V229"
    result["evidence_rows_accepted"] = len(seen)
    result["evidence_ingestion_status"] = "VALIDATED_NO_ESTIMATION"
    result["motion_ready_car_count"] = sum(
        car["motion_readiness"] == "READY_FOR_SEPARATE_REVIEW" for car in cars)
    result["force_ready_car_count"] = sum(
        car["force_readiness"] == "READY_FOR_SEPARATE_REVIEW" for car in cars)
    return result


__all__ = ["UNITS", "BOUNDS", "APPROVED_SOURCE_KINDS",
           "ingest_approved_physical_evidence_v229"]
