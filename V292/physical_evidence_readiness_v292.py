"""V292 — auditable readiness matrix for physical calibration of the 18 cars.

This report exposes missing evidence. It never estimates or fills vehicle physics.
"""
from __future__ import annotations

from typing import Any, Mapping

from V228.f1_vehicle_physical_characteristics_register_v228 import (
    ALL_PHYSICAL_FIELDS, FORCE_FIELDS, MOTION_FIELDS,
    build_vehicle_physical_register_v228,
)
from V229.f1_validated_physical_evidence_v229 import UNITS


def build_physical_evidence_readiness_v292(
    register: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    source = register if register is not None else build_vehicle_physical_register_v228()
    cars = source.get("cars") if isinstance(source, Mapping) else None
    if not isinstance(cars, list) or len(cars) != 18:
        raise ValueError("V292 requires exactly 18 official car records")

    seen: set[str] = set()
    rows = []
    total_missing = 0
    motion_ready = force_ready = fully_ready = 0

    for car in cars:
        if not isinstance(car, Mapping):
            raise ValueError("V292 car records must be mappings")
        car_id = car.get("car_id")
        if not isinstance(car_id, str) or not car_id.strip() or car_id in seen:
            raise ValueError("V292 requires 18 unique non-empty car IDs")
        seen.add(car_id)
        values = car.get("physical_characteristics")
        evidence = car.get("evidence")
        if not isinstance(values, Mapping) or not isinstance(evidence, Mapping):
            raise ValueError(f"V292 physical values/evidence missing for {car_id}")

        missing = []
        unverified = []
        for field in ALL_PHYSICAL_FIELDS:
            value = values.get(field)
            proof = evidence.get(field)
            if value is None:
                if proof is not None:
                    raise ValueError(f"V292 evidence exists without a value: {car_id}/{field}")
                missing.append(field)
            else:
                if not isinstance(proof, Mapping) or proof.get("approval_status") != "approved":
                    unverified.append(field)
                    continue
                if proof.get("unit") != UNITS[field]:
                    unverified.append(field)

        if unverified:
            raise ValueError(
                f"V292 refuses unapproved or unit-mismatched values for {car_id}: {unverified}"
            )

        missing_motion = [field for field in MOTION_FIELDS if field in missing]
        missing_force = [field for field in FORCE_FIELDS if field in missing]
        car_motion_ready = not missing_motion
        car_force_ready = not missing_force
        motion_ready += int(car_motion_ready)
        force_ready += int(car_force_ready)
        fully_ready += int(not missing)
        total_missing += len(missing)
        rows.append({
            "car_id": car_id,
            "driver": car.get("driver", car_id),
            "team": car.get("team"),
            "missing_motion_fields": missing_motion,
            "missing_force_fields": missing_force,
            "missing_field_count": len(missing),
            "motion_ready": car_motion_ready,
            "force_ready": car_force_ready,
            "fully_calibrated": not missing,
        })

    if len(seen) != 18:
        raise ValueError("V292 requires 18 unique official car IDs")

    return {
        "version": "V292",
        "car_count": 18,
        "required_field_count_per_car": len(ALL_PHYSICAL_FIELDS),
        "motion_field_count_per_car": len(MOTION_FIELDS),
        "force_field_count_per_car": len(FORCE_FIELDS),
        "total_evidence_gaps": total_missing,
        "motion_ready_car_count": motion_ready,
        "force_ready_car_count": force_ready,
        "fully_calibrated_car_count": fully_ready,
        "status": "READY_FOR_EVIDENCE_COLLECTION" if total_missing else "ALL_FIELDS_PRESENT_REQUIRES_REVIEW",
        "cars": rows,
        "governance": {
            "physical_values_estimated": False,
            "physical_values_added": False,
            "unapproved_values_accepted": False,
            "static_v120_ratings_reinterpreted": False,
        },
    }


__all__ = ["build_physical_evidence_readiness_v292"]
