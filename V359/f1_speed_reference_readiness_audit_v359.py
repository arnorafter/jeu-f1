"""V359 — audit the evidence and readiness of circuit speed references.

This audit is diagnostic only. It does not change V130 values, V132 geometry,
V223 profiles, V161 dynamics, lap anchors, or any sporting calibration.
"""
from __future__ import annotations

from typing import Any

from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132

CATEGORY_ORDER_V359 = ("slow", "medium", "fast", "straight")
CATEGORY_LABELS_V359 = {
    "slow": "Virage lent",
    "medium": "Virage moyen",
    "fast": "Virage rapide",
    "straight": "Ligne droite",
}


def build_speed_reference_readiness_audit_v359() -> dict[str, Any]:
    """Return a reproducible 18-circuit audit without altering source inputs."""
    reference = load_base_chrono_reference_v130()
    geometry = load_detailed_portion_geometry_v132()
    method = reference["method"]
    speeds = method["segment_speed_reference_kmh"]
    origin = method.get("segment_speed_reference_origin")
    status = method.get("segment_speed_reference_status")

    if tuple(speeds) != CATEGORY_ORDER_V359 and set(speeds) != set(CATEGORY_ORDER_V359):
        raise ValueError("V130 speed-reference categories do not match the four physical segments")
    if set(geometry["portions_by_gp"]) != set(reference["circuits"]):
        raise ValueError("V130 anchors and V132 detailed geometry do not cover the same circuits")

    circuits: list[dict[str, Any]] = []
    for gp, portions in geometry["portions_by_gp"].items():
        distance_by_category = {category: 0.0 for category in CATEGORY_ORDER_V359}
        count_by_category = {category: 0 for category in CATEGORY_ORDER_V359}
        radii_by_category: dict[str, list[float]] = {
            category: [] for category in CATEGORY_ORDER_V359
        }
        for portion in portions:
            category = portion["segment"]
            distance_by_category[category] += float(portion["length_m"])
            count_by_category[category] += 1
            radii_by_category[category].append(float(portion["radius_m"]))
        total_distance = sum(distance_by_category.values())
        metadata = geometry["circuit_metadata"][gp]
        circuits.append({
            "gp": gp,
            "portion_count": len(portions),
            "total_geometry_length_m": round(total_distance, 3),
            "category_distance_m": {
                key: round(value, 3) for key, value in distance_by_category.items()
            },
            "category_distance_share_pct": {
                key: round(100.0 * value / total_distance, 3)
                for key, value in distance_by_category.items()
            },
            "category_portion_count": count_by_category,
            "radius_range_m": {
                key: {
                    "min": round(min(values), 3) if values else None,
                    "max": round(max(values), 3) if values else None,
                    "unique_values": len(set(values)),
                }
                for key, values in radii_by_category.items()
            },
            "geometry_quality_note": metadata.get("quality_note"),
            "source_length_difference_vs_geojson_pct": metadata.get("length_difference_pct"),
        })

    return {
        "version": "V359",
        "scope": "DIAGNOSTIC_ONLY_NO_PRODUCTION_CALIBRATION",
        "official_circuit_count": len(circuits),
        "speed_reference_kmh": {
            key: float(speeds[key]) for key in CATEGORY_ORDER_V359
        },
        "speed_reference_origin": origin,
        "speed_reference_status": status,
        "speed_reference_is_global_not_circuit_specific": True,
        "speed_reference_categories": list(CATEGORY_ORDER_V359),
        "evidence_audit": {
            "raw_gps_samples_embedded_in_v130_reference_json": False,
            "sample_counts_and_segment_assignment_records_embedded": False,
            "reproducible_averaging_calculation_embedded": False,
            "underlying_workbook_named_by_source_metadata": reference.get("source", {}).get("workbook"),
            "per_circuit_measured_speed_profiles_available_from_v130": False,
            "v132_radius_values_are_available": True,
            "v223_uses_radius_to_derive_speed": False,
            "v223_uses_four_category_speed_references": True,
            "v161_interpolates_between_successive_speed_points": True,
        },
        "readiness": {
            "production_ready": False,
            "reason_codes": [
                "GLOBAL_FOUR_CATEGORY_MEANS_ARE_NOT_CIRCUIT_SPECIFIC",
                "SOURCE_GPS_SAMPLE_ROWS_AND_SAMPLE_COUNTS_NOT_RECORDED_IN_REFERENCE_JSON",
                "AVERAGING_AND_CATEGORY_ASSIGNMENT_CALCULATION_NOT_REPRODUCIBLE_FROM_REPOSITORY_MANIFEST",
                "V132_RADIUS_DATA_HAS_NO_VALIDATED_RADIUS_TO_SPEED_MODEL",
                "V223_PROFILE_IS_A_CATEGORY_ENVELOPE_NOT_AN_EMPIRICAL_GPS_SPEED_TRACE",
                "V161_LINEAR_INTERPOLATION_IS_NOT_A_VALIDATED_BRAKING_OR_CORNERING_MODEL",
                "GEOMETRY_QUALITY_WARNINGS_REMAIN_FOR_SOME_CIRCUITS",
            ],
            "required_before_production": [
                "Recover and version the permitted source GPS samples or a reproducible, auditable extraction with provenance and sample counts.",
                "Document the exact filtering, lap selection, category assignment and averaging method for the four reference values.",
                "Validate a per-circuit speed profile against independent GPS or timing evidence, retaining uncertainty and coverage.",
                "Validate the use of V132 radii and the speed transition/braking model against data before changing V223 or V161.",
                "Resolve or explicitly bound each circuit geometry quality warning.",
                "Run comparative lap and sector validation against approved anchors without changing frozen anchors or coefficients.",
            ],
        },
        "circuits": circuits,
        "preservation": {
            "source_speed_values_changed": False,
            "geometry_changed": False,
            "lap_anchors_changed": False,
            "vehicle_coefficients_changed": False,
            "sporting_rules_changed": False,
        },
    }


__all__ = ["build_speed_reference_readiness_audit_v359"]
