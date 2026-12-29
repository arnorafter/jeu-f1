"""V324 — complete source coverage matrix for all 18 calendar circuits."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V183_PATH = ROOT / "V183" / "v183_event_definition_comparison_v183.json"
V62_PATH = ROOT / "V324" / "v324_source_extract_v324.json"
V183_MAP = {
    "Australia": "australia", "Australie": "australia", "Autriche": "austria", "Espagne": "barcelona",
    "Brazil": "brazil", "Brésil": "brazil", "Canada": "canada",
    "Chine": "china", "Japon": "japan", "Mexico": "mexico", "Mexique": "mexico",
    "États-Unis": "austin",
}
def build_v324_matrix():
    v183 = json.loads(V183_PATH.read_text(encoding="utf-8"))
    v62 = json.loads(V62_PATH.read_text(encoding="utf-8"))
    v183_by = {x["circuit"]: x for x in v183["circuits"]}
    raw_by = {x["Circuit"]: x for x in v62["raw_telemetry"]}
    agg_by = {x["Circuit"]: x for x in v62["aggregate_telemetry"]}
    rows = []
    for g in v62["geometry_coverage"]:
        name = g["Circuit"]
        slug = V183_MAP.get(name)
        empirical = v183_by.get(slug)
        raw = raw_by.get(name)
        agg = agg_by.get(name)
        if empirical:
            status = "V183_BROAD_REFERENCE"
            six = {k: empirical["broad"][src] for k, src in {
                "strong_braking_m":"strong_braking", "medium_braking_m":"medium_braking",
                "fast_corner_m":"fast_corner", "slow_corner_m":"slow_corner",
                "acceleration_out_corner_m":"acceleration_out",
                "acceleration_relaunch_m":"acceleration_relaunch"}.items()}
        else:
            status = "RAW_AUXILIARY_ONLY" if raw else ("AGGREGATE_AUXILIARY_ONLY" if agg else "GEOMETRY_ONLY_NO_CONTINUOUS_TELEMETRY")
            six = None
        rows.append({
            "gp": name, "geometry": g, "coverage_status": status,
            "v183_reference_method": "V183 broad" if empirical else None,
            "v183_six_feature_distances_m": six,
            "raw_telemetry_auxiliary": raw,
            "aggregate_telemetry_auxiliary": agg,
        })
    summary = {
        "calendar_gp_count": len(rows),
        "v183_reference_circuits": sum(x["coverage_status"] == "V183_BROAD_REFERENCE" for x in rows),
        "raw_auxiliary_only_circuits": sum(x["coverage_status"] == "RAW_AUXILIARY_ONLY" for x in rows),
        "aggregate_auxiliary_only_circuits": sum(x["coverage_status"] == "AGGREGATE_AUXILIARY_ONLY" for x in rows),
        "geometry_only_circuits": sum(x["coverage_status"] == "GEOMETRY_ONLY_NO_CONTINUOUS_TELEMETRY" for x in rows),
        "six_feature_v183_distance_cells": sum(len(x["v183_six_feature_distances_m"] or {}) for x in rows),
        "v183_definition": "broad",
        "v177_v178_status": "historical comparison only",
        "no_imputation": True,
        "auxiliary_metrics_not_converted_to_feature_distances": True,
        "pilot_scores_or_v4_coefficients_changed": False,
    }
    return {"version":"V324", "summary":summary, "rows":rows}

def validate_v324_matrix(report=None):
    report = report or build_v324_matrix()
    s = report["summary"]
    expected = (18, 9, 4, 3, 2, 54)
    actual = (s["calendar_gp_count"], s["v183_reference_circuits"], s["raw_auxiliary_only_circuits"], s["aggregate_auxiliary_only_circuits"], s["geometry_only_circuits"], s["six_feature_v183_distance_cells"])
    if actual != expected: raise ValueError(f"V324 coverage mismatch: {actual}")
    if not s["no_imputation"] or not s["auxiliary_metrics_not_converted_to_feature_distances"] or s["pilot_scores_or_v4_coefficients_changed"]:
        raise ValueError("V324 governance invariant failed")
    japan = next(x for x in report["rows"] if x["gp"] == "Japon")
    if japan["v183_six_feature_distances_m"]["acceleration_out_corner_m"] != 3833.2:
        raise ValueError("Japan V183 broad value regressed")
    for row in report["rows"]:
        if row["coverage_status"] != "V183_BROAD_REFERENCE" and row["v183_six_feature_distances_m"] is not None:
            raise ValueError("Non-V183 circuit must not be assigned V183 distances")
    return True

if __name__ == "__main__":
    r = build_v324_matrix()
    validate_v324_matrix(r)
    print(json.dumps(r["summary"], ensure_ascii=False, indent=2))
