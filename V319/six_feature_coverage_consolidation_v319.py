"""V319 — 18-GP × six-feature measured-coverage consolidation.

V319 consumes candidate intervals produced by the V311–V318 pipeline.
It never converts V307 telemetry percentages or V308 category counts into
feature metres. V310 geometry lengths remain labelled candidates, not measured
coverage. Missing inputs remain missing; output is diagnostic only.
"""
from __future__ import annotations

from V307.circuit_empirical_demand_v307 import CIRCUIT_DEMAND_V307
from V310.six_feature_geometry_telemetry_crosswalk_v310 import (
    SIX_FEATURE_CROSSWALK_V310,
)
from V318.exclusive_distance_allocation_v318 import allocate_exclusive_distance

FEATURE_TO_INTERVAL = {
    "braking_performance_strong_m": "braking_strong",
    "braking_mastery_medium_m": "braking_medium",
    "fast_corner_m": "fast_corner",
    "slow_corner_m": "slow_corner",
    "acceleration_out_corner_m": "acceleration_out",
    "acceleration_relaunch_m": "relaunch",
}
GP_ORDER = tuple(row["gp"] for row in CIRCUIT_DEMAND_V307)


def build_v319_coverage(candidate_intervals_by_gp=None):
    """Build 108 GP/feature rows; intervals are optional and must be V318-ready.

    candidate_intervals_by_gp: {GP: [{"feature": V318 feature,
      "start_m": float, "end_m": float}, ...]}
    """
    supplied = candidate_intervals_by_gp or {}
    unknown = set(supplied) - set(GP_ORDER)
    if unknown:
        raise ValueError(f"Unknown GP(s): {sorted(unknown)}")

    telemetry = {r["gp"]: r for r in CIRCUIT_DEMAND_V307}
    geometry = {r["gp"]: r for r in SIX_FEATURE_CROSSWALK_V310}
    output = []
    per_gp = []
    for gp in GP_ORDER:
        intervals = supplied.get(gp, [])
        allocation = allocate_exclusive_distance(intervals)
        allocated = allocation["distance_by_feature_m"]
        gp_rows = []
        for field, interval_feature in FEATURE_TO_INTERVAL.items():
            metres = allocated[interval_feature]
            row = {
                "gp": gp,
                "feature": field,
                "allocated_distance_m": metres,
                "coverage_status": "ALLOCATED_FROM_CANDIDATE_INTERVALS" if metres > 0 else "MISSING_CANDIDATE_INTERVALS",
                "telemetry_kind": telemetry[gp]["telemetry_kind"],
                "telemetry_valid_samples": telemetry[gp].get("valid_samples"),
                "geometry_candidate_m": geometry[gp]["feature_lengths_m"][field],
                "geometry_candidate_status": geometry[gp]["geometry_candidate_status"],
                "telemetry_distance_reference_available": (
                    telemetry[gp]["brake_active_distance_pct"] is not None
                    if field.startswith("braking_")
                    else telemetry[gp]["full_throttle_distance_pct"] is not None
                    if field.startswith("acceleration_")
                    else False
                ),
                "diagnostic_only": True,
            }
            output.append(row)
            gp_rows.append(row)
        allocated_features = sum(r["allocated_distance_m"] > 0 for r in gp_rows)
        per_gp.append({
            "gp": gp,
            "features_allocated": allocated_features,
            "features_missing": 6 - allocated_features,
            "exclusive_union_distance_m": allocation["union_distance_m"],
            "allocated_distance_m": allocation["allocated_distance_m"],
            "distance_conservation_ok": abs(
                allocation["union_distance_m"] - allocation["allocated_distance_m"]
            ) <= 1e-8,
            "telemetry_kind": telemetry[gp]["telemetry_kind"],
        })

    summary = {
        "gp_count": len(GP_ORDER),
        "feature_count": len(FEATURE_TO_INTERVAL),
        "gp_feature_cells": len(output),
        "cells_with_allocated_intervals": sum(
            r["coverage_status"] == "ALLOCATED_FROM_CANDIDATE_INTERVALS" for r in output
        ),
        "cells_missing_intervals": sum(
            r["coverage_status"] == "MISSING_CANDIDATE_INTERVALS" for r in output
        ),
        "telemetry_sources": {
            kind: sum(r["telemetry_kind"] == kind for r in telemetry.values())
            for kind in ("raw", "aggregate", "geometry_only")
        },
        "all_distance_conservation_checks_pass": all(
            r["distance_conservation_ok"] for r in per_gp
        ),
        "no_geometry_or_telemetry_imputation": True,
        "diagnostic_only": True,
    }
    return {"summary": summary, "rows": output, "per_gp": per_gp}


def validate_v319_report(report):
    summary = report["summary"]
    if summary["gp_count"] != 18 or summary["feature_count"] != 6 or summary["gp_feature_cells"] != 108:
        raise ValueError("V319 must expose exactly 18 × 6 = 108 coverage cells")
    if len(report["rows"]) != 108 or len(report["per_gp"]) != 18:
        raise ValueError("V319 row cardinality mismatch")
    if not summary["no_geometry_or_telemetry_imputation"]:
        raise ValueError("V319 must preserve source separation")
    if not summary["all_distance_conservation_checks_pass"]:
        raise ValueError("V319 exclusive distance conservation failed")
    for row in report["rows"]:
        if row["geometry_candidate_status"] != "GEOMETRY_DERIVED_CANDIDATE_NOT_VALIDATED":
            raise ValueError(f"{row['gp']}: geometry candidate was mislabelled")
        if row["allocated_distance_m"] < 0:
            raise ValueError(f"{row['gp']}: negative allocated distance")
        if row["telemetry_kind"] == "geometry_only" and row["telemetry_valid_samples"] is not None:
            raise ValueError(f"{row['gp']}: geometry-only telemetry was invented")
    return True


V319_EMPTY_REPORT = build_v319_coverage()
validate_v319_report(V319_EMPTY_REPORT)
