"""V183 — join raw telemetry quality and GPS/centerline geometry gates.
This is a readiness inventory only. It never creates or modifies lap times,
physics coefficients, driver scores, or game rules.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any

OFFICIAL_CIRCUIT_MAP = (
    ("Abu Dhabi", "abu_dhabi"), ("Mexico", "mexico"), ("Canada", "canada"),
    ("Brazil", "brazil"), ("Australia", "australia"), ("Silverstone", "silverstone"),
    ("Monza", "monza"), ("Imola", "imola"), ("Espagne", "barcelona"),
    ("Autriche", "austria"), ("Zandvoort", "zandvoort"), ("Japon", "japan"),
    ("Belgique", "spa"), ("Bahreïn", "bahrain"), ("États-Unis", "austin"),
    ("Chine", "china"), ("Hockenheim", "hockenheim"), ("Nürburgring", "nurburgring"),
)

def build_readiness_audit_v183(base_chrono: dict[str, Any], quality: dict[str, Any], alignment: dict[str, Any]) -> dict[str, Any]:
    official = tuple(base_chrono["circuits"].keys())
    expected = tuple(name for name, _ in OFFICIAL_CIRCUIT_MAP)
    if official != expected:
        raise ValueError("V183 requires the exact 18 official circuits in V130 order")
    quality_by_circuit = {row["circuit"]: row for row in quality.get("circuits_detail", [])}
    alignment_by_circuit = {row["circuit"]: row for row in alignment.get("circuits", [])}
    exclusions = {row["circuit"]: row["reason"] for row in alignment.get("exclusions", [])}
    rows = []
    for official_name, source_key in OFFICIAL_CIRCUIT_MAP:
        raw = quality_by_circuit.get(source_key)
        geometry = alignment_by_circuit.get(source_key)
        if raw is None:
            raw_status = "no_2024_qualifying_raw_data"
        elif raw["valid_laps"] == raw["laps"] and raw["laps"] == 6:
            raw_status = "pass"
        else:
            raw_status = "reject"
        if geometry is not None:
            geometry_status, geometry_reason = geometry["status"], None
        elif source_key in exclusions:
            geometry_status = "not_assessed_insufficient_geometry"
            geometry_reason = exclusions[source_key]
        else:
            geometry_status, geometry_reason = "not_assessed_no_2024_gps_reference", None
        eligible = raw_status == "pass" and geometry_status == "pass"
        anchor = base_chrono["circuits"][official_name]
        rows.append({
            "circuit": official_name, "source_key": source_key,
            "chrono_anchor_year": anchor.get("anchor_source_year", 2024),
            "chrono_anchor_session": anchor.get("anchor_session"),
            "raw_telemetry_status": raw_status,
            "raw_laps": raw["laps"] if raw else 0,
            "raw_valid_laps": raw["valid_laps"] if raw else 0,
            "mean_car_coverage_pct": raw["mean_car_coverage_pct"] if raw else None,
            "mean_location_coverage_pct": raw["mean_location_coverage_pct"] if raw else None,
            "geometry_status": geometry_status,
            "geometry_alignment_max_rmse_m": geometry.get("max_alignment_rmse_m") if geometry else None,
            "geometry_centerline_min_coverage_pct": geometry.get("min_centerline_coverage_pct") if geometry else None,
            "geometry_direction_min_consistency_pct": geometry.get("min_direction_consistency_pct") if geometry else None,
            "geometry_reason": geometry_reason,
            "eligible_for_empirical_calibration": eligible,
            "next_action": ("run_dense_car_data_to_gps_portion_mapping_and_validate_coverage" if eligible else
                "collect_qualifying_raw_data" if raw_status == "no_2024_qualifying_raw_data" else
                "repair_or_replace_centerline_geometry" if geometry_status == "reject" else
                "obtain_detailed_centerline_geometry" if geometry_status == "not_assessed_insufficient_geometry" else
                "review_raw_telemetry_quality"),
        })
    eligible_rows = [row for row in rows if row["eligible_for_empirical_calibration"]]
    return {
        "version": "V183", "scope": "readiness_inventory_only_no_physics_or_game_changes",
        "source_versions": ["V130", "V181", "V182"],
        "method": {
            "raw_quality_gate": "all six reference laps valid in V181; 94% stream coverage and 200 samples minimum",
            "geometry_gate": "V182 status must be pass (rigid alignment, centerline coverage, direction and length checks)",
            "eligibility": "both gates must pass; this is permission to begin detailed mapping, not proof calibration is complete",
        },
        "summary": {
            "official_circuits": len(rows),
            "raw_data_pass": sum(row["raw_telemetry_status"] == "pass" for row in rows),
            "geometry_pass": sum(row["geometry_status"] == "pass" for row in rows),
            "empirical_calibration_candidates": len(eligible_rows),
            "candidate_reference_laps": sum(row["raw_valid_laps"] for row in eligible_rows),
            "geometry_rejected": sum(row["geometry_status"] == "reject" for row in rows),
            "geometry_insufficient": sum(row["geometry_status"] == "not_assessed_insufficient_geometry" for row in rows),
            "no_2024_raw_reference": sum(row["raw_telemetry_status"] == "no_2024_qualifying_raw_data" for row in rows),
        },
        "circuits": rows,
        "governance": {"all_18_official_circuits_retained": len(rows) == 18, "chrono_anchors_modified": False,
            "provisional_v132_segment_speeds_modified": False, "production_coefficients_modified": False,
            "driver_scores_used": False, "sporting_rules_modified": False, "game_simulation_started": False},
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-chrono", type=Path, required=True)
    parser.add_argument("--quality", type=Path, required=True)
    parser.add_argument("--alignment", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = [json.loads(path.read_text(encoding="utf-8")) for path in (args.base_chrono, args.quality, args.alignment)]
    result = build_readiness_audit_v183(*inputs)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False))

if __name__ == "__main__":
    main()